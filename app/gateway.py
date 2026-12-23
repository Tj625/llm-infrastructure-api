"""Gateway: rate limit -> cache -> provider -> metrics."""
import hashlib, time
from dataclasses import dataclass
from .cache import ResponseCache
from .providers import Provider, default_provider
from .ratelimit import RateLimiter

class RateLimitExceeded(Exception):
    pass

@dataclass
class Completion:
    text: str
    model: str
    provider: str
    cached: bool
    latency_ms: float

class Metrics:
    def __init__(self) -> None:
        self.requests = self.errors = self.rate_limited = 0
        self.total_latency_ms = 0.0
    def snapshot(self, cache: ResponseCache) -> dict:
        return {
            "requests": self.requests, "errors": self.errors,
            "rate_limited": self.rate_limited,
            "cache_hits": cache.hits, "cache_misses": cache.misses,
            "avg_latency_ms": round(self.total_latency_ms / self.requests, 2) if self.requests else 0.0,
        }

class Gateway:
    def __init__(self, provider: Provider | None = None,
                 cache: ResponseCache | None = None,
                 limiter: RateLimiter | None = None) -> None:
        self.provider = provider or default_provider()
        self.cache = cache or ResponseCache()
        self.limiter = limiter or RateLimiter()
        self.metrics = Metrics()

    def complete(self, prompt: str, model: str = "default", client_id: str = "anonymous") -> Completion:
        if not prompt.strip():
            raise ValueError("prompt is required")
        if not self.limiter.allow(client_id):
            self.metrics.rate_limited += 1
            raise RateLimitExceeded("rate limit exceeded")
        start = time.perf_counter()
        key = hashlib.sha256(f"{model}\n{prompt}".encode()).hexdigest()
        cached_text = self.cache.get(key)
        self.metrics.requests += 1
        if cached_text is not None:
            latency = (time.perf_counter() - start) * 1000
            self.metrics.total_latency_ms += latency
            return Completion(cached_text, model, self.provider.name, True, latency)
        try:
            text = self.provider.complete(prompt, model)
        except Exception:
            self.metrics.errors += 1
            raise
        self.cache.set(key, text)
        latency = (time.perf_counter() - start) * 1000
        self.metrics.total_latency_ms += latency
        return Completion(text, model, self.provider.name, False, latency)
