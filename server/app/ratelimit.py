from collections import defaultdict, deque
import time

from fastapi import HTTPException, Request

# In-memory sliding-window buckets: {(scope, client_ip): deque[timestamps]}
_BUCKETS: dict[tuple[str, str], deque[float]] = defaultdict(deque)


def reset_rate_limits() -> None:
    """Clear all rate-limit buckets (used by tests)."""
    _BUCKETS.clear()


def rate_limit(scope: str, limit: int, window_seconds: int = 60):
    """Return a FastAPI dependency enforcing `limit` requests per `window_seconds`."""

    async def dependency(request: Request) -> None:
        client_ip = request.client.host if request.client else "unknown"
        key = (scope, client_ip)
        now = time.monotonic()
        cutoff = now - window_seconds
        bucket = _BUCKETS[key]
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            retry_after = max(1, int(window_seconds - (now - bucket[0])))
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
                headers={"Retry-After": str(retry_after)},
            )
        bucket.append(now)

    return dependency
