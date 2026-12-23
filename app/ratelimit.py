"""Per-client token-bucket rate limiter."""
import time

class RateLimiter:
    def __init__(self, capacity: int = 20, refill_per_second: float = 1.0) -> None:
        self.capacity, self.refill = capacity, refill_per_second
        self._buckets: dict[str, tuple[float, float]] = {}

    def allow(self, client_id: str) -> bool:
        now = time.monotonic()
        tokens, last = self._buckets.get(client_id, (float(self.capacity), now))
        tokens = min(self.capacity, tokens + (now - last) * self.refill)
        if tokens >= 1.0:
            self._buckets[client_id] = (tokens - 1.0, now)
            return True
        self._buckets[client_id] = (tokens, now)
        return False
