import unittest

from src.fifo_cache import FIFOCache


class TestFIFOCache(unittest.TestCase):
    def test_cache_hit(self):
        cache = FIFOCache(2)
        cache.put("a", 1)
        self.assertEqual(cache.get("a"), 1)

    def test_cache_miss(self):
        cache = FIFOCache(2)
        self.assertIsNone(cache.get("missing"))

    def test_fifo_eviction_order(self):
        cache = FIFOCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")
        cache.put("c", 3)
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)
        self.assertEqual(cache.get("c"), 3)

    def test_update_existing_key(self):
        cache = FIFOCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("a", 10)
        self.assertEqual(cache.get("a"), 10)
        cache.put("c", 3)
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)

    def test_capacity_one(self):
        cache = FIFOCache(1)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)

    def test_invalid_capacity(self):
        for bad_capacity in (0, -3, 1.5, "2", True):
            with self.assertRaises(ValueError):
                FIFOCache(bad_capacity)


if __name__ == "__main__":
    unittest.main()
