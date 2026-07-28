from typing import Optional
from pydantic import BaseModel, Field


class IncidentPredictionRequest(BaseModel):
    incident_text: str = Field(
        ...,
        example="Payment API timeout increased and downstream database is unavailable."
    )


class RolloutConfigUpdateRequest(BaseModel):
    active_model: Optional[str] = None
    shadow_enabled: Optional[bool] = None

    canary_enabled: Optional[bool] = None
    canary_model: Optional[str] = None
    canary_percent: Optional[int] = None

    ab_test_enabled: Optional[bool] = None
    ab_test_model: Optional[str] = None
    ab_test_percent: Optional[int] = None


class FeedbackRequest(BaseModel):
    request_id: str
    actual_severity: str
    was_correct: Optional[bool] = None


class RollbackEvaluationRequest(BaseModel):
    min_feedback_count: int = 5
    min_accuracy_gap: float = 0.05
    max_v2_latency_ms: float = 100.0