def _safe_value(value, default=0):
    if value is None:
        return default
    return value


def build_continuous_learning_status(experiment_summary, readiness_report):
    total_predictions = experiment_summary.get("total_predictions", 0)
    total_feedback = experiment_summary.get("total_feedback", 0)

    models = experiment_summary.get("models", {})
    v1 = models.get("v1", {})
    v2 = models.get("v2", {})

    v1_accuracy = _safe_value(v1.get("accuracy"), 0)
    v2_accuracy = _safe_value(v2.get("accuracy"), 0)

    feedback_coverage = 0
    if total_predictions > 0:
        feedback_coverage = round(total_feedback / total_predictions, 4)

    accuracy_gap = round(v1_accuracy - v2_accuracy, 4)

    drift_detected = False
    drift_reason = "No major model quality drift detected."

    if v2_accuracy > 0 and accuracy_gap >= 0.2:
        drift_detected = True
        drift_reason = "Model v2 is performing significantly below model v1 based on feedback accuracy."

    if feedback_coverage < 0.5:
        learning_readiness = "needs_more_feedback"
        recommendation = "Collect more feedback before making retraining or rollout decisions."
    elif drift_detected:
        learning_readiness = "retraining_recommended"
        recommendation = "Retraining or investigation is recommended before increasing model v2 rollout."
    else:
        learning_readiness = "continuous_learning_ready"
        recommendation = "The system has enough feedback signals to support continued monitoring and controlled learning."

    return {
        "learning_readiness": learning_readiness,
        "total_predictions": total_predictions,
        "total_feedback": total_feedback,
        "feedback_coverage": feedback_coverage,
        "model_quality": {
            "v1_accuracy": v1_accuracy,
            "v2_accuracy": v2_accuracy,
            "accuracy_gap": accuracy_gap
        },
        "drift_detection": {
            "drift_detected": drift_detected,
            "reason": drift_reason
        },
        "readiness_context": {
            "enterprise_readiness_level": readiness_report.get("readiness_level"),
            "passed_checks": readiness_report.get("passed_checks"),
            "total_checks": readiness_report.get("total_checks")
        },
        "recommendation": recommendation
    }
