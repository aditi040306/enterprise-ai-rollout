import requests


BASE_URL = "http://127.0.0.1:8000"

payload = {
    "incident_text": "Payment service is down and users cannot complete checkout"
}


def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def test_missing_api_key():
    print_section("1. Missing API Key Test")

    response = requests.post(
        f"{BASE_URL}/predict",
        json=payload
    )

    print("Status Code:", response.status_code)
    print("Response:", response.json())


def test_invalid_api_key():
    print_section("2. Invalid API Key Test")

    response = requests.post(
        f"{BASE_URL}/predict",
        headers={"x-api-key": "wrong-key"},
        json=payload
    )

    print("Status Code:", response.status_code)
    print("Response:", response.json())


def test_valid_api_key():
    print_section("3. Valid API Key Test")

    response = requests.post(
        f"{BASE_URL}/predict",
        headers={"x-api-key": "enterprise-client-key"},
        json=payload
    )

    print("Status Code:", response.status_code)
    print("Response:", response.json())


def test_security_status():
    print_section("4. Security Status Test")

    response = requests.get(f"{BASE_URL}/security/status")

    print("Status Code:", response.status_code)
    print("Response:", response.json())


def test_rate_limit():
    print_section("5. Rate Limit Test")

    for i in range(22):
        response = requests.post(
            f"{BASE_URL}/predict",
            headers={"x-api-key": "enterprise-client-key"},
            json=payload
        )

        print(f"Request {i + 1}: Status Code {response.status_code}")

        if response.status_code == 429:
            print("Rate limit response:", response.json())
            break


if __name__ == "__main__":
    test_missing_api_key()
    test_invalid_api_key()
    test_valid_api_key()
    test_security_status()
    test_rate_limit()
