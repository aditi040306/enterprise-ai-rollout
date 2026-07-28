from threading import Lock
from datetime import datetime
from statistics import mean


class ModelPerformanceTracker:
    def __init__(self):
        self._lock = Lock()
        self.predictions = {}

        self.model_stats = {
            "v1": {
                "total_predictions": 0,
                "feedback_count": 0,
                "correct_predictions": 0,
                "latencies_ms": []
            },
            "v2": {
                "total_predictions": 0,
                "feedback_count": 0,
                "correct_predictions": 0,
                "latencies_ms": []
            }
        }

    def record_prediction(self, request_id, model_version, predicted_severity, latency_ms):
        with self._lock:
            self.predictions[request_id] = {
                "request_id": request_id,
                "model_version": model_version,
                "predicted_severity": predicted_severity,
                "latency_ms": latency_ms,
                "created_at": datetime.utcnow().isoformat(),
                "feedback_received": False
            }

            if model_version not in self.model_stats:
                self.model_stats[model_version] = {
                    "total_predictions": 0,
                    "feedback_count": 0,
                    "correct_predictions": 0,
                    "latencies_ms": []
                }

            self.model_stats[model_version]["total_predictions"] += 1
            self.model_stats[model_version]["latencies_ms"].append(latency_ms)

    def record_feedback(self, request_id, actual_severity, was_correct=None):
        with self._lock:
            prediction = self.predictions.get(request_id)

            if not prediction:
                return {
                    "status": "not_found",
                    "message": "Request ID not found"
                }

            if prediction["feedback_received"]:
                return {
                    "status": "duplicate",
                    "message": "Feedback already received for this request"
                }

            predicted_severity = prediction["predicted_severity"]
            model_version = prediction["model_version"]

            if was_correct is None:
                was_correct = predicted_severity == actual_severity

            prediction["actual_severity"] = actual_severity
            prediction["was_correct"] = was_correct
            prediction["feedback_received"] = True
            prediction["feedback_at"] = datetime.utcnow().isoformat()

            self.model_stats[model_version]["feedback_count"] += 1

            if was_correct:
                self.model_stats[model_version]["correct_predictions"] += 1

            return {
                "status": "recorded",
                "request_id": request_id,
                "model_version": model_version,
                "predicted_severity": predicted_severity,
                "actual_severity": actual_severity,
                "was_correct": was_correct
            }

    def summary(self):
        with self._lock:
            result = {}

            for model_version, stats in self.model_stats.items():
                feedback_count = stats["feedback_count"]
                correct_predictions = stats["correct_predictions"]
                latencies = stats["latencies_ms"]

                accuracy = None
                if feedback_count > 0:
                    accuracy = round(correct_predictions / feedback_count, 4)

                avg_latency = round(mean(latencies), 4) if latencies else 0

                result[model_version] = {
                    "total_predictions": stats["total_predictions"],
                    "feedback_count": feedback_count,
                    "correct_predictions": correct_predictions,
                    "accuracy": accuracy,
                    "average_latency_ms": avg_latency
                }

            return result


performance_tracker = ModelPerformanceTracker()