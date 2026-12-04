import time

from src.fifo_cache import FIFOCache
from src.lru_cache import LRUCache
from src.no_cache import NoCache


def _run_trace(cache, trace, is_baseline=False):
    hits = 0
    misses = 0
    start = time.perf_counter()

    for key in trace:
        result = cache.get(key)
        if not is_baseline:
            if result is None:
                misses += 1
                cache.put(key, 1)
            else:
                hits += 1

    elapsed = time.perf_counter() - start

    if is_baseline:
        total = cache.requests
        hits = cache.hits
        misses = cache.misses
    else:
        total = hits + misses

    hit_ratio = hits / total if total > 0 else 0.0
    miss_ratio = misses / total if total > 0 else 0.0

    return {
        "total_requests": total,
        "hits": hits,
        "misses": misses,
        "hit_ratio": hit_ratio,
        "miss_ratio": miss_ratio,
        "execution_time": elapsed,
    }


def evaluate_policies(trace, capacity):
    requests = list(trace)
    return {
        "LRU": _run_trace(LRUCache(capacity), requests),
        "FIFO": _run_trace(FIFOCache(capacity), requests),
        "No-Cache": _run_trace(NoCache(capacity), requests, is_baseline=True),
    }
