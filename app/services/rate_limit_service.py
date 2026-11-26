from collections import deque
import threading
import time


class RateLimiter:
    """Thread-safe sliding-window rate limiter keyed by client identifier."""

    def __init__(self):
        self._hits = {}
        self._lock = threading.Lock()

    def is_allowed(self, key, max_requests, window_seconds=60):
        """Return True if the request is within the limit, False otherwise."""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            timestamps = self._hits.setdefault(key, deque())
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()
            if len(timestamps) >= max_requests:
                return False
            timestamps.append(now)
            return True

    def reset(self):
        """Clear all recorded request timestamps."""
        with self._lock:
            self._hits.clear()


rate_limiter = RateLimiter()
