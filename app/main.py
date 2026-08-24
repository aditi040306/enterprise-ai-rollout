from fastapi import FastAPI, HTTPException, Depends
import time

from api.schemas import (
    IncidentPredictionRequest,
    RolloutConfigUpdateRequest,
    FeedbackRequest,
    RollbackEvaluationRequest
)
from api.model_router import predict_with_rollout
from rollout.rollout_manager import rollout_manager
from monitoring.metrics import metrics_store
from queue_worker.worker import async_prediction_queue
from evaluation.performance_tracker import performance_tracker
from rollout.rollback_manager import rollback_evaluator
from storage.audit_db import audit_store

from security.api_key_auth import validate_api_key
from security.rate_limiter import rate_limiter

from governance.readiness_report import build_enterprise_readiness_report
from learning.continuous_learning import build_continuous_learning_status


app = FastAPI(
    title="Enterprise AI Rollout Testbed",
    description="AI API scaling prototype with enterprise readiness, security, rate limiting, rollout monitoring, rollback, audit logging, and continuous learning readiness.",
    version="8.0.0"
)


@app.on_event("startup")
def startup_event():
    async_prediction_queue.start(
        predict_function=predict_with_rollout,
        metrics_store=metrics_store
    )


@app.on_event("shutdown")
def shutdown_event():
    async_prediction_queue.stop()


@app.get("/")
def root():
    return {
        "message": "Enterprise AI Rollout Testbed API",
        "week": 8,
        "features": [
            "synchronous prediction",
            "asynchronous prediction",
            "API key authentication",
            "client identity validation",
            "rate limiting",
            "shadow deployment",
            "canary rollout",
            "A/B testing",
            "feedback collection",
            "model performance tracking",
            "automated rollback",
            "monitoring metrics",
            "persistent audit logging",
            "experiment reporting",
            "enterprise readiness reporting",
            "SLO monitoring",
            "continuous learning readiness",
            "drift detection",
            "retraining recommendation"
        ]
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/security/status")
def security_status():
    return {
        "api_key_authentication": "enabled",
        "rate_limiting": "enabled",
        "supported_clients": [
            "enterprise-client",
            "partner-client"
        ],
        "protected_endpoints": [
            "/predict",
            "/predict/async"
        ]
    }


@app.post("/predict")
def predict_sync(
    request: IncidentPredictionRequest,
    client_context=Depends(validate_api_key)
):
    start_time = time.time()

    rate_limit_info = rate_limiter.check_limit(
        client_id=client_context["client_id"],
        limit_per_minute=client_context["rate_limit_per_minute"]
    )

    try:
        prediction = predict_with_rollout(request.incident_text)
        latency_ms = (time.time() - start_time) * 1000
        latency_ms = round(latency_ms, 4)

        metrics_store.record_request(
            request_type="sync",
            model_version=prediction.get("model_version", "v1"),
            latency_ms=latency_ms,
            success=True
        )

        prediction["latency_ms"] = latency_ms
        prediction["client_id"] = client_context["client_id"]
        prediction["client_name"] = client_context["client_name"]
        prediction["rate_limit"] = rate_limit_info

        performance_tracker.record_prediction(
            request_id=prediction["request_id"],
            model_version=prediction.get("model_version", "v1"),
            predicted_severity=prediction.get("severity"),
            latency_ms=latency_ms
        )

        audit_store.record_prediction(
            request_id=prediction["request_id"],
            request_type="sync",
            incident_text=request.incident_text,
            model_version=prediction.get("model_version", "v1"),
            rollout_mode=prediction.get("rollout_mode"),
            experiment_group=prediction.get("experiment_group"),
            predicted_severity=prediction.get("severity"),
            confidence=prediction.get("confidence"),
            latency_ms=latency_ms
        )

        return prediction

    except Exception as exception:
        latency_ms = (time.time() - start_time) * 1000

        metrics_store.record_request(
            request_type="sync",
            model_version="unknown",
            latency_ms=round(latency_ms, 4),
            success=False
        )

        raise HTTPException(status_code=500, detail=str(exception))


@app.post("/predict/async")
def predict_async(
    request: IncidentPredictionRequest,
    client_context=Depends(validate_api_key)
):
    rate_limit_info = rate_limiter.check_limit(
        client_id=client_context["client_id"],
        limit_per_minute=client_context["rate_limit_per_minute"]
    )

    response = async_prediction_queue.submit_job(request.incident_text)

    response["client_id"] = client_context["client_id"]
    response["client_name"] = client_context["client_name"]
    response["rate_limit"] = rate_limit_info

    return response


@app.get("/predict/async/{job_id}")
def get_async_prediction(job_id: str):
    job = async_prediction_queue.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return job


@app.get("/queue/status")
def get_queue_status():
    return async_prediction_queue.status()


@app.get("/metrics")
def get_metrics():
    return metrics_store.snapshot(
        queue_size=async_prediction_queue.queue_size()
    )


@app.get("/rollout/config")
def get_rollout_config():
    return rollout_manager.get_config()


@app.post("/rollout/config")
def update_rollout_config(request: RolloutConfigUpdateRequest):
    if hasattr(request, "model_dump"):
        updates = request.model_dump(exclude_unset=True)
    else:
        updates = request.dict(exclude_unset=True)

    return rollout_manager.update_config(updates)


@app.post("/feedback")
def submit_feedback(request: FeedbackRequest):
    result = performance_tracker.record_feedback(
        request_id=request.request_id,
        actual_severity=request.actual_severity,
        was_correct=request.was_correct
    )

    if result.get("status") == "recorded":
        audit_store.record_feedback(
            request_id=request.request_id,
            actual_severity=request.actual_severity,
            was_correct=result.get("was_correct")
        )

    return result


@app.get("/model/performance")
def get_model_performance():
    return performance_tracker.summary()


@app.post("/rollback/evaluate")
def evaluate_rollback(request: RollbackEvaluationRequest):
    result = rollback_evaluator.evaluate(
        min_feedback_count=request.min_feedback_count,
        min_accuracy_gap=request.min_accuracy_gap,
        max_v2_latency_ms=request.max_v2_latency_ms
    )

    audit_store.record_rollback_event(result)

    return result


@app.get("/experiment/summary")
def get_experiment_summary():
    return audit_store.get_experiment_summary()


@app.get("/readiness/report")
def get_readiness_report():
    metrics_snapshot = metrics_store.snapshot(
        queue_size=async_prediction_queue.queue_size()
    )

    experiment_summary = audit_store.get_experiment_summary()

    security_status_payload = {
        "api_key_authentication": "enabled",
        "rate_limiting": "enabled",
        "supported_clients": [
            "enterprise-client",
            "partner-client"
        ],
        "protected_endpoints": [
            "/predict",
            "/predict/async"
        ]
    }

    rollout_config = rollout_manager.get_config()

    return build_enterprise_readiness_report(
        metrics_snapshot=metrics_snapshot,
        experiment_summary=experiment_summary,
        security_status=security_status_payload,
        rollout_config=rollout_config
    )


@app.get("/learning/status")
def get_learning_status():
    metrics_snapshot = metrics_store.snapshot(
        queue_size=async_prediction_queue.queue_size()
    )

    experiment_summary = audit_store.get_experiment_summary()

    security_status_payload = {
        "api_key_authentication": "enabled",
        "rate_limiting": "enabled",
        "supported_clients": [
            "enterprise-client",
            "partner-client"
        ],
        "protected_endpoints": [
            "/predict",
            "/predict/async"
        ]
    }

    rollout_config = rollout_manager.get_config()

    readiness_report = build_enterprise_readiness_report(
        metrics_snapshot=metrics_snapshot,
        experiment_summary=experiment_summary,
        security_status=security_status_payload,
        rollout_config=rollout_config
    )

    return build_continuous_learning_status(
        experiment_summary=experiment_summary,
        readiness_report=readiness_report
    )