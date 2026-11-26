import threading
import time


class TTLCache:
    """Thread-safe in-memory key-value cache with per-entry TTL expiration."""

    def __init__(self):
        self._store = {}
        self._lock = threading.Lock()

    def get(self, key):
        """Return cached value if present and not expired, otherwise None."""
        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            value, expires_at = entry
            if now >= expires_at:
                del self._store[key]
                return None
            return value

    def set(self, key, value, ttl_seconds):
        """Store a value with a TTL in seconds."""
        expires_at = time.monotonic() + ttl_seconds
        with self._lock:
            self._store[key] = (value, expires_at)

    def clear(self):
        """Remove all cached entries."""
        with self._lock:
            self._store.clear()


api_cache = TTLCache()
