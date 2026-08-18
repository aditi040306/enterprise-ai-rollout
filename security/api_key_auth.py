from fastapi import Header, HTTPException


VALID_API_KEYS = {
    "enterprise-client-key": {
        "client_id": "enterprise-client",
        "client_name": "Enterprise Incident Management System",
        "allowed_models": ["v1", "v2"],
        "rate_limit_per_minute": 20
    },
    "partner-client-key": {
        "client_id": "partner-client",
        "client_name": "Partner Support Platform",
        "allowed_models": ["v1"],
        "rate_limit_per_minute": 10
    }
}


def validate_api_key(x_api_key: str = Header(default=None)):
    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="Missing API key. Please provide x-api-key header."
        )

    client = VALID_API_KEYS.get(x_api_key)

    if not client:
        raise HTTPException(
            status_code=403,
            detail="Invalid API key."
        )

    return client
