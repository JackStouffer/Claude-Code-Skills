import threading
import time
from collections import OrderedDict


class TTLCache:
    def __init__(self, maxsize, ttl, clock=time.monotonic):
        if maxsize < 1:
            raise ValueError("maxsize must be at least 1")
        self._maxsize = maxsize
        self._ttl = ttl
        self._clock = clock
        self._lock = threading.Lock()
        self._entries = OrderedDict()  # key -> (value, expires_at), oldest write first

    def get(self, key):
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                return None
            value, expires_at = entry
            if self._clock() >= expires_at:
                del self._entries[key]
                return None
            return value

    def set(self, key, value):
        with self._lock:
            if key not in self._entries and len(self._entries) >= self._maxsize:
                self._entries.popitem(last=False)
            self._entries[key] = (value, self._clock() + self._ttl)
            self._entries.move_to_end(key)
