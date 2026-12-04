import random


def generate_strong_locality(size, capacity, seed=42):
    rng = random.Random(seed)
    hot_size = max(1, capacity // 2)
    hot_keys = [f"hot_{i}" for i in range(hot_size)]
    cold_keys = [f"cold_{i}" for i in range(capacity * 4)]
    trace = []
    for _ in range(size):
        if rng.random() < 0.85:
            trace.append(rng.choice(hot_keys))
        else:
            trace.append(rng.choice(cold_keys))
    return trace


def generate_cyclic(size, capacity):
    cycle_len = capacity + max(2, capacity // 2)
    return [f"cyc_{i % cycle_len}" for i in range(size)]


def generate_mostly_unique(size, capacity, seed=42):
    rng = random.Random(seed)
    repeat_pool = [f"rep_{i}" for i in range(max(1, capacity // 2))]
    trace = []
    for i in range(size):
        if rng.random() < 0.90:
            trace.append(f"uniq_{i}")
        else:
            trace.append(rng.choice(repeat_pool))
    return trace


def generate_repeated_requests(size, capacity):
    small_set = max(1, min(3, capacity))
    return [f"key_{i % small_set}" for i in range(size)]


def generate_shifting_working_set(size, capacity, seed=42):
    rng = random.Random(seed)
    phases = 4
    phase_len = max(1, size // phases)
    hot_size = max(1, capacity // 2)
    trace = []
    for i in range(size):
        phase = min(phases - 1, i // phase_len)
        base = phase * capacity
        if rng.random() < 0.90:
            offset = rng.randrange(hot_size)
            trace.append(f"ws_{base + offset}")
        else:
            trace.append(f"noise_{rng.randrange(capacity * 3)}")
    return trace


def generate_all_traces(size, capacity, seed=42):
    return {
        "Strong Locality": generate_strong_locality(size, capacity, seed),
        "Cyclic": generate_cyclic(size, capacity),
        "Mostly Unique": generate_mostly_unique(size, capacity, seed),
        "Repeated Requests": generate_repeated_requests(size, capacity),
        "Shifting Working Set": generate_shifting_working_set(size, capacity, seed),
    }
