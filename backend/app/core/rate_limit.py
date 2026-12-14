"""Tiny in-process sliding-window rate limiter (per key)."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque


class SlidingWindowRateLimiter:
    """Allow at most ``limit`` events per ``window_sec`` for each key."""

    def __init__(self, limit: int, window_sec: float = 60.0) -> None:
        self.limit = max(1, limit)
        self.window_sec = window_sec
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            q = self._hits[key]
            cutoff = now - self.window_sec
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= self.limit:
                return False
            q.append(now)
            return True


# Shared limiter for live GitHub fetches
github_fetch_limiter = SlidingWindowRateLimiter(limit=10, window_sec=60.0)
