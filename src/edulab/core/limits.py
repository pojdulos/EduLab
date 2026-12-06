from collections import OrderedDict, deque
from threading import Lock
from time import monotonic
from fastapi import HTTPException

class AttemptLimiter:
    """Bounded, process-local sliding window. Deploy with one worker."""
    def __init__(self, limit=10, window=60, capacity=4096):
        self.limit, self.window, self.capacity = limit, window, capacity
        self.entries = OrderedDict()
        self.lock = Lock()

    def check(self, key):
        now = monotonic()
        with self.lock:
            while self.entries:
                first = next(iter(self.entries))
                if self.entries[first][-1] > now - self.window:
                    break
                self.entries.popitem(last=False)
            if key not in self.entries and len(self.entries) >= self.capacity:
                raise HTTPException(429, "Too many attempts")
            queue = self.entries.setdefault(key, deque())
            while queue and queue[0] <= now - self.window:
                queue.popleft()
            if len(queue) >= self.limit:
                raise HTTPException(429, "Too many attempts")
            queue.append(now)
            self.entries.move_to_end(key)
