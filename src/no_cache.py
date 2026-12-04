class NoCache:
    def __init__(self, capacity=0):
        self.capacity = capacity
        self.requests = 0
        self.misses = 0
        self.hits = 0

    def get(self, key):
        self.requests += 1
        self.misses += 1
        return None

    def put(self, key, value):
        pass
