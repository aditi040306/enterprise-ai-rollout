import time
from threading import Lock
from fastapi import HTTPException


class InMemoryRateLimiter:
    def __init__(self):
        self._requests = {}
        self._lock = Lock()

    def check_limit(self, client_id, limit_per_minute):
        current_time = time.time()
        window_start = current_time - 60

        with self._lock:
            existing_requests = self._requests.get(client_id, [])

            recent_requests = [
                request_time
                for request_time in existing_requests
                if request_time >= window_start
            ]

            if len(recent_requests) >= limit_per_minute:
                raise HTTPException(
                    status_code=429,
                    detail=f"Rate limit exceeded for client {client_id}. Limit is {limit_per_minute} requests per minute."
                )

            recent_requests.append(current_time)
            self._requests[client_id] = recent_requests

            return {
                "client_id": client_id,
                "limit_per_minute": limit_per_minute,
                "requests_used": len(recent_requests),
                "requests_remaining": limit_per_minute - len(recent_requests)
            }


rate_limiter = InMemoryRateLimiter()
