import requests
import json


BASE_URL = "http://127.0.0.1:8000"


def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def create_sample_prediction():
    print_section("1. Create Sample Prediction")

    response = requests.post(
        f"{BASE_URL}/predict",
        headers={"x-api-key": "partner-client-key"},
        json={
            "incident_text": "Database latency is increasing and users are reporting slow checkout"
        }
    )

    print("Status Code:", response.status_code)
    print("Response:")
    print(json.dumps(response.json(), indent=2))


def test_readiness_report():
    print_section("2. Enterprise Readiness Report")

    response = requests.get(f"{BASE_URL}/readiness/report")

    print("Status Code:", response.status_code)
    print("Response:")
    print(json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    create_sample_prediction()
    test_readiness_report()
