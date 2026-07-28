import requests
import time


BASE_URL = "http://127.0.0.1:8000"


TEST_CASES = [
    {
        "incident_text": "Database maintenance completed successfully.",
        "actual_severity": "Low"
    },
    {
        "incident_text": "Internal API documentation was updated.",
        "actual_severity": "Low"
    },
    {
        "incident_text": "Queue dashboard page was refreshed by admin.",
        "actual_severity": "Low"
    },
    {
        "incident_text": "Minor warning observed in background batch process.",
        "actual_severity": "Medium"
    },
    {
        "incident_text": "Payment API timeout increased and downstream database is unavailable.",
        "actual_severity": "Critical"
    }
]


def configure_ab_test():
    response = requests.post(
        f"{BASE_URL}/rollout/config",
        json={
            "active_model": "v1",
            "shadow_enabled": True,
            "canary_enabled": False,
            "canary_percent": 0,
            "ab_test_enabled": True,
            "ab_test_model": "v2",
            "ab_test_percent": 50
        },
        timeout=10
    )

    print("A/B Test Config:")
    print(response.json())


def send_prediction_and_feedback(total_rounds=40):
    for index in range(total_rounds):
        test_case = TEST_CASES[index % len(TEST_CASES)]

        prediction_response = requests.post(
            f"{BASE_URL}/predict",
            json={
                "incident_text": test_case["incident_text"]
            },
            timeout=10
        )

        prediction = prediction_response.json()

        feedback_response = requests.post(
            f"{BASE_URL}/feedback",
            json={
                "request_id": prediction["request_id"],
                "actual_severity": test_case["actual_severity"]
            },
            timeout=10
        )

        print(
            f"{index + 1}: "
            f"group={prediction.get('experiment_group')}, "
            f"model={prediction.get('model_version')}, "
            f"predicted={prediction.get('severity')}, "
            f"actual={test_case['actual_severity']}, "
            f"feedback={feedback_response.json().get('was_correct')}"
        )


def print_performance():
    response = requests.get(
        f"{BASE_URL}/model/performance",
        timeout=10
    )

    print("\nModel Performance:")
    print(response.json())


def evaluate_rollback():
    response = requests.post(
        f"{BASE_URL}/rollback/evaluate",
        json={
            "min_feedback_count": 3,
            "min_accuracy_gap": 0.05,
            "max_v2_latency_ms": 100.0
        },
        timeout=10
    )

    print("\nRollback Evaluation:")
    print(response.json())


if __name__ == "__main__":
    configure_ab_test()
    send_prediction_and_feedback(total_rounds=40)

    time.sleep(1)

    print_performance()
    evaluate_rollback()