import os
import sqlite3
import json
from threading import Lock
from datetime import datetime


class AuditStore:
    def __init__(self, db_path="data/audit_events.db"):
        self.db_path = db_path
        self._lock = Lock()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_database()

    def _connect(self):
        connection = sqlite3.connect(self.db_path, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        return connection

    def init_database(self):
        with self._lock:
            with self._connect() as connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS predictions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        request_id TEXT UNIQUE,
                        request_type TEXT,
                        incident_text TEXT,
                        model_version TEXT,
                        rollout_mode TEXT,
                        experiment_group TEXT,
                        predicted_severity TEXT,
                        confidence REAL,
                        latency_ms REAL,
                        created_at TEXT
                    )
                """)

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS feedback (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        request_id TEXT,
                        actual_severity TEXT,
                        was_correct INTEGER,
                        created_at TEXT
                    )
                """)

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS rollback_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        rollback_triggered INTEGER,
                        reason TEXT,
                        v1_accuracy REAL,
                        v2_accuracy REAL,
                        rollout_config TEXT,
                        performance TEXT,
                        created_at TEXT
                    )
                """)

                connection.commit()

    def record_prediction(
        self,
        request_id,
        request_type,
        incident_text,
        model_version,
        rollout_mode,
        experiment_group,
        predicted_severity,
        confidence,
        latency_ms
    ):
        with self._lock:
            with self._connect() as connection:
                connection.execute("""
                    INSERT OR REPLACE INTO predictions (
                        request_id,
                        request_type,
                        incident_text,
                        model_version,
                        rollout_mode,
                        experiment_group,
                        predicted_severity,
                        confidence,
                        latency_ms,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    request_id,
                    request_type,
                    incident_text,
                    model_version,
                    rollout_mode,
                    experiment_group,
                    predicted_severity,
                    confidence,
                    latency_ms,
                    datetime.utcnow().isoformat()
                ))

                connection.commit()

    def record_feedback(self, request_id, actual_severity, was_correct):
        with self._lock:
            with self._connect() as connection:
                connection.execute("""
                    INSERT INTO feedback (
                        request_id,
                        actual_severity,
                        was_correct,
                        created_at
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    request_id,
                    actual_severity,
                    1 if was_correct else 0,
                    datetime.utcnow().isoformat()
                ))

                connection.commit()

    def record_rollback_event(self, rollback_result):
        rollout_config = (
            rollback_result.get("updated_rollout_config")
            or rollback_result.get("current_rollout_config")
            or {}
        )

        performance = rollback_result.get("performance", {})

        with self._lock:
            with self._connect() as connection:
                connection.execute("""
                    INSERT INTO rollback_events (
                        rollback_triggered,
                        reason,
                        v1_accuracy,
                        v2_accuracy,
                        rollout_config,
                        performance,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    1 if rollback_result.get("rollback_triggered") else 0,
                    rollback_result.get("reason"),
                    rollback_result.get("v1_accuracy"),
                    rollback_result.get("v2_accuracy"),
                    json.dumps(rollout_config),
                    json.dumps(performance),
                    datetime.utcnow().isoformat()
                ))

                connection.commit()

    def get_experiment_summary(self):
        with self._lock:
            with self._connect() as connection:
                total_predictions = connection.execute("""
                    SELECT COUNT(*) AS count FROM predictions
                """).fetchone()["count"]

                total_feedback = connection.execute("""
                    SELECT COUNT(*) AS count FROM feedback
                """).fetchone()["count"]

                model_summary = {}

                for model_version in ["v1", "v2"]:
                    prediction_row = connection.execute("""
                        SELECT 
                            COUNT(*) AS total_predictions,
                            COALESCE(AVG(latency_ms), 0) AS average_latency_ms
                        FROM predictions
                        WHERE model_version = ?
                    """, (model_version,)).fetchone()

                    feedback_row = connection.execute("""
                        SELECT
                            COUNT(feedback.id) AS feedback_count,
                            COALESCE(SUM(CASE WHEN feedback.was_correct = 1 THEN 1 ELSE 0 END), 0) AS correct_predictions
                        FROM feedback
                        JOIN predictions
                            ON feedback.request_id = predictions.request_id
                        WHERE predictions.model_version = ?
                    """, (model_version,)).fetchone()

                    feedback_count = feedback_row["feedback_count"]
                    correct_predictions = feedback_row["correct_predictions"]

                    accuracy = None
                    if feedback_count > 0:
                        accuracy = round(correct_predictions / feedback_count, 4)

                    model_summary[model_version] = {
                        "total_predictions": prediction_row["total_predictions"],
                        "feedback_count": feedback_count,
                        "correct_predictions": correct_predictions,
                        "accuracy": accuracy,
                        "average_latency_ms": round(prediction_row["average_latency_ms"], 4)
                    }

                latest_rollback = connection.execute("""
                    SELECT rollback_triggered, reason, created_at
                    FROM rollback_events
                    ORDER BY id DESC
                    LIMIT 1
                """).fetchone()

                rollback_summary = None
                if latest_rollback:
                    rollback_summary = {
                        "rollback_triggered": bool(latest_rollback["rollback_triggered"]),
                        "reason": latest_rollback["reason"],
                        "created_at": latest_rollback["created_at"]
                    }

                recommendation = self._build_recommendation(
                    model_summary=model_summary,
                    rollback_summary=rollback_summary
                )

                return {
                    "total_predictions": total_predictions,
                    "total_feedback": total_feedback,
                    "models": model_summary,
                    "latest_rollback": rollback_summary,
                    "recommendation": recommendation
                }

    def _build_recommendation(self, model_summary, rollback_summary):
        if rollback_summary and rollback_summary["rollback_triggered"]:
            return "Keep model v1 active because rollback was triggered."

        v1_accuracy = model_summary["v1"]["accuracy"]
        v2_accuracy = model_summary["v2"]["accuracy"]

        if v1_accuracy is None or v2_accuracy is None:
            return "Collect more feedback before making a rollout decision."

        if v2_accuracy >= v1_accuracy:
            return "Model v2 is performing within expectations. Continue evaluation or increase rollout gradually."

        return "Keep model v1 active and investigate model v2 before further rollout."


audit_store = AuditStore()