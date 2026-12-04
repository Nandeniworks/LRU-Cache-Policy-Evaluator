import unittest

from src.lru_cache import LRUCache


class TestLRUCache(unittest.TestCase):
    def test_cache_hit(self):
        cache = LRUCache(2)
        cache.put("a", 1)
        self.assertEqual(cache.get("a"), 1)

    def test_cache_miss(self):
        cache = LRUCache(2)
        self.assertIsNone(cache.get("missing"))

    def test_lru_eviction_order(self):
        cache = LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")
        cache.put("c", 3)
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("c"), 3)

    def test_update_existing_key(self):
        cache = LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("a", 10)
        cache.put("c", 3)
        self.assertEqual(cache.get("a"), 10)
        self.assertIsNone(cache.get("b"))

    def test_capacity_one(self):
        cache = LRUCache(1)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)

    def test_invalid_capacity(self):
        for bad_capacity in (0, -3, 1.5, "2", True):
            with self.assertRaises(ValueError):
                LRUCache(bad_capacity)


if __name__ == "__main__":
    unittest.main()
