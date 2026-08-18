def _check_status(condition):
    return "pass" if condition else "needs_attention"


def _safe_accuracy(model_summary):
    accuracy = model_summary.get("accuracy")
    if accuracy is None:
        return 0
    return accuracy


def build_enterprise_readiness_report(
    metrics_snapshot,
    experiment_summary,
    security_status,
    rollout_config
):
    v1_summary = experiment_summary.get("models", {}).get("v1", {})
    v2_summary = experiment_summary.get("models", {}).get("v2", {})
    latest_rollback = experiment_summary.get("latest_rollback")

    v1_accuracy = _safe_accuracy(v1_summary)
    v2_accuracy = _safe_accuracy(v2_summary)

    average_latency_ms = metrics_snapshot.get("average_latency_ms", 0)
    p95_latency_ms = metrics_snapshot.get("p95_latency_ms", 0)
    total_predictions = experiment_summary.get("total_predictions", 0)
    total_feedback = experiment_summary.get("total_feedback", 0)

    readiness_checks = {
        "api_security": {
            "status": _check_status(
                security_status.get("api_key_authentication") == "enabled"
                and security_status.get("rate_limiting") == "enabled"
            ),
            "details": "API key authentication and rate limiting should be enabled for protected prediction endpoints."
        },
        "observability": {
            "status": _check_status(metrics_snapshot is not None),
            "details": "Metrics endpoint should provide request count, latency, model usage, and queue visibility."
        },
        "persistent_audit_logging": {
            "status": _check_status(total_predictions > 0),
            "details": "Prediction events should be persisted for auditability and traceability."
        },
        "feedback_collection": {
            "status": _check_status(total_feedback > 0),
            "details": "Feedback records should be available to evaluate model quality."
        },
        "rollback_readiness": {
            "status": _check_status(latest_rollback is not None),
            "details": "Rollback evaluation should be available before expanding model rollout."
        },
        "latency_slo": {
            "status": _check_status(p95_latency_ms <= 100),
            "details": "p95 latency should remain under 100 ms for this prototype."
        },
        "model_quality": {
            "status": _check_status(v1_accuracy >= 0.8),
            "details": "Active model accuracy should remain at or above the minimum quality threshold."
        }
    }

    passed_checks = sum(
        1
        for check in readiness_checks.values()
        if check["status"] == "pass"
    )

    total_checks = len(readiness_checks)

    if passed_checks == total_checks:
        readiness_level = "ready_for_controlled_enterprise_pilot"
        recommendation = "The system is ready for a controlled enterprise pilot with continued monitoring."
    elif passed_checks >= 5:
        readiness_level = "partially_ready"
        recommendation = "The system has strong readiness signals but should address remaining gaps before broader rollout."
    else:
        readiness_level = "not_ready"
        recommendation = "The system needs additional reliability, monitoring, or governance improvements before enterprise rollout."

    return {
        "readiness_level": readiness_level,
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "recommendation": recommendation,
        "slo_summary": {
            "average_latency_ms": average_latency_ms,
            "p95_latency_ms": p95_latency_ms,
            "latency_threshold_ms": 100
        },
        "model_summary": {
            "v1_accuracy": v1_accuracy,
            "v2_accuracy": v2_accuracy,
            "active_model": rollout_config.get("active_model"),
            "latest_rollback": latest_rollback
        },
        "security_summary": {
            "api_key_authentication": security_status.get("api_key_authentication"),
            "rate_limiting": security_status.get("rate_limiting"),
            "protected_endpoints": security_status.get("protected_endpoints")
        },
        "readiness_checks": readiness_checks
    }
