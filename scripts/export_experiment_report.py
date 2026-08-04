import os
import sys
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

from storage.audit_db import audit_store


REPORT_PATH = "docs/week5_experiment_report.md"


def build_report():
    summary = audit_store.get_experiment_summary()

    v1 = summary["models"]["v1"]
    v2 = summary["models"]["v2"]
    rollback = summary["latest_rollback"]

    lines = [
        "# Week 5 Experiment Report",
        "",
        f"Generated at: {datetime.utcnow().isoformat()} UTC",
        "",
        "## Objective",
        "",
        "Week 5 focuses on persistent monitoring, audit logging, and experiment reporting for the enterprise AI rollout testbed.",
        "",
        "## Overall Summary",
        "",
        f"- Total predictions: {summary['total_predictions']}",
        f"- Total feedback records: {summary['total_feedback']}",
        f"- Recommendation: {summary['recommendation']}",
        "",
        "## Model v1 Performance",
        "",
        f"- Total predictions: {v1['total_predictions']}",
        f"- Feedback count: {v1['feedback_count']}",
        f"- Correct predictions: {v1['correct_predictions']}",
        f"- Accuracy: {v1['accuracy']}",
        f"- Average latency ms: {v1['average_latency_ms']}",
        "",
        "## Model v2 Performance",
        "",
        f"- Total predictions: {v2['total_predictions']}",
        f"- Feedback count: {v2['feedback_count']}",
        f"- Correct predictions: {v2['correct_predictions']}",
        f"- Accuracy: {v2['accuracy']}",
        f"- Average latency ms: {v2['average_latency_ms']}",
        "",
        "## Rollback Summary",
        ""
    ]

    if rollback:
        lines.extend([
            f"- Rollback triggered: {rollback['rollback_triggered']}",
            f"- Reason: {rollback['reason']}",
            f"- Evaluated at: {rollback['created_at']}",
        ])
    else:
        lines.append("- No rollback event recorded yet.")

    lines.extend([
        "",
        "## Research Interpretation",
        "",
        "The experiment shows how enterprise AI systems can retain evidence of predictions, feedback, model performance, and rollback decisions. This persistent audit trail is important for monitoring, governance, debugging, and evaluating whether a new model version should continue rollout or be rolled back.",
        ""
    ])

    return "\n".join(lines)


if __name__ == "__main__":
    report = build_report()

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        file.write(report)

    print(f"Experiment report generated: {REPORT_PATH}")
