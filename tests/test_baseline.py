import unittest

from src.no_cache import NoCache


class TestNoCache(unittest.TestCase):
    def test_single_request(self):
        cache = NoCache()
        result = cache.get("a")
        cache.put("a", 1)
        self.assertIsNone(result)
        self.assertEqual(cache.requests, 1)
        self.assertEqual(cache.misses, 1)
        self.assertEqual(cache.hits, 0)

    def test_multiple_requests(self):
        cache = NoCache()
        for key in ("a", "b", "c"):
            self.assertIsNone(cache.get(key))
            cache.put(key, key)
        self.assertEqual(cache.requests, 3)
        self.assertEqual(cache.misses, 3)
        self.assertEqual(cache.hits, 0)

    def test_repeated_requests(self):
        cache = NoCache()
        for _ in range(4):
            self.assertIsNone(cache.get("a"))
            cache.put("a", 1)
        self.assertEqual(cache.requests, 4)
        self.assertEqual(cache.misses, 4)
        self.assertEqual(cache.hits, 0)

    def test_empty_input_zero_requests(self):
        cache = NoCache()
        for key in ():
            cache.get(key)
        self.assertEqual(cache.requests, 0)
        self.assertEqual(cache.misses, 0)
        self.assertEqual(cache.hits, 0)


if __name__ == "__main__":
    unittest.main()
