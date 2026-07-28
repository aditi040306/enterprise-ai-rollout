from evaluation.performance_tracker import performance_tracker
from rollout.rollout_manager import rollout_manager


class RollbackEvaluator:
    def evaluate(self, min_feedback_count=5, min_accuracy_gap=0.05, max_v2_latency_ms=100.0):
        performance = performance_tracker.summary()

        v1 = performance.get("v1", {})
        v2 = performance.get("v2", {})

        v1_feedback = v1.get("feedback_count", 0)
        v2_feedback = v2.get("feedback_count", 0)

        if v1_feedback < min_feedback_count or v2_feedback < min_feedback_count:
            return {
                "rollback_triggered": False,
                "reason": "Not enough feedback data to evaluate rollback",
                "v1_feedback_count": v1_feedback,
                "v2_feedback_count": v2_feedback,
                "performance": performance,
                "current_rollout_config": rollout_manager.get_config()
            }

        v1_accuracy = v1.get("accuracy")
        v2_accuracy = v2.get("accuracy")

        if v1_accuracy is not None and v2_accuracy is not None:
            if v2_accuracy + min_accuracy_gap < v1_accuracy:
                updated_config = rollout_manager.update_config({
                    "active_model": "v1",
                    "canary_enabled": False,
                    "canary_percent": 0,
                    "ab_test_enabled": False
                })

                return {
                    "rollback_triggered": True,
                    "reason": "Model v2 accuracy is below model v1 beyond allowed threshold",
                    "v1_accuracy": v1_accuracy,
                    "v2_accuracy": v2_accuracy,
                    "updated_rollout_config": updated_config,
                    "performance": performance
                }

        v2_latency = v2.get("average_latency_ms", 0)

        if v2_latency > max_v2_latency_ms:
            updated_config = rollout_manager.update_config({
                "active_model": "v1",
                "canary_enabled": False,
                "canary_percent": 0,
                "ab_test_enabled": False
            })

            return {
                "rollback_triggered": True,
                "reason": "Model v2 latency exceeded threshold",
                "v2_average_latency_ms": v2_latency,
                "updated_rollout_config": updated_config,
                "performance": performance
            }

        return {
            "rollback_triggered": False,
            "reason": "Model v2 is within rollback thresholds",
            "performance": performance,
            "current_rollout_config": rollout_manager.get_config()
        }


rollback_evaluator = RollbackEvaluator()