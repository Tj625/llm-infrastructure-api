"""TTL + LRU response cache."""
import time
from collections import OrderedDict

class ResponseCache:
    def __init__(self, max_size: int = 256, ttl_seconds: float = 300.0) -> None:
        self.max_size, self.ttl = max_size, ttl_seconds
        self._data: OrderedDict[str, tuple[float, str]] = OrderedDict()
        self.hits = self.misses = 0

    def get(self, key: str) -> str | None:
        item = self._data.get(key)
        if item is None:
            self.misses += 1
            return None
        expires, value = item
        if time.monotonic() > expires:
            del self._data[key]
            self.misses += 1
            return None
        self._data.move_to_end(key)
        self.hits += 1
        return value

    def set(self, key: str, value: str) -> None:
        self._data[key] = (time.monotonic() + self.ttl, value)
        self._data.move_to_end(key)
        while len(self._data) > self.max_size:
            self._data.popitem(last=False)
