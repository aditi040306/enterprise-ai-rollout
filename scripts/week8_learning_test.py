import requests
import json


BASE_URL = "http://127.0.0.1:8000"


def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def test_learning_status():
    print_section("Week 8 Continuous Learning Status")

    response = requests.get(f"{BASE_URL}/learning/status")

    print("Status Code:", response.status_code)
    print("Response:")
    print(json.dumps(response.json(), indent=2))


def test_readiness_context():
    print_section("Enterprise Readiness Context")

    response = requests.get(f"{BASE_URL}/readiness/report")

    print("Status Code:", response.status_code)
    print("Response:")
    print(json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    test_learning_status()
    test_readiness_context()
