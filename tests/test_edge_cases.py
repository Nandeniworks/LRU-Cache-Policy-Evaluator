import unittest

from src.doubly_linked_list import DoublyLinkedList, Node
from src.evaluator import evaluate_policies


class TestDoublyLinkedList(unittest.TestCase):
    def test_empty_removal_returns_none(self):
        linked_list = DoublyLinkedList()
        self.assertIsNone(linked_list.remove_lru())

    def test_add_and_remove_lru_in_order(self):
        linked_list = DoublyLinkedList()
        first, second = Node("first"), Node("second")
        linked_list.add_to_mru(first)
        linked_list.add_to_mru(second)
        self.assertIs(linked_list.remove_lru(), first)
        self.assertIs(linked_list.remove_lru(), second)
        self.assertIsNone(linked_list.remove_lru())

    def test_move_node_to_mru(self):
        linked_list = DoublyLinkedList()
        first, second = Node("first"), Node("second")
        linked_list.add_to_mru(first)
        linked_list.add_to_mru(second)
        linked_list.move_to_mru(first)
        self.assertIs(linked_list.remove_lru(), second)
        self.assertIs(linked_list.remove_lru(), first)

    def test_pointer_integrity(self):
        linked_list = DoublyLinkedList()
        first, second, third = Node("a"), Node("b"), Node("c")
        linked_list.add_to_mru(first)
        linked_list.add_to_mru(second)
        linked_list.add_to_mru(third)
        linked_list.move_to_mru(first)
        removed = linked_list.remove_lru()
        self.assertIs(removed, second)
        self.assertIsNone(removed.prev)
        self.assertIsNone(removed.next)
        self.assertIs(linked_list.head.next, third)
        self.assertIs(third.prev, linked_list.head)
        self.assertIs(third.next, first)
        self.assertIs(first.prev, third)
        self.assertIs(first.next, linked_list.tail)
        self.assertIs(linked_list.tail.prev, first)


class TestEvaluatorAndWorkloads(unittest.TestCase):
    def _assert_valid_results(self, results, expected_total):
        expected_policies = {"LRU", "FIFO", "No-Cache"}
        expected_metrics = {
            "total_requests",
            "hits",
            "misses",
            "hit_ratio",
            "miss_ratio",
            "execution_time",
        }
        self.assertEqual(set(results.keys()), expected_policies)
        for metrics in results.values():
            self.assertEqual(set(metrics.keys()), expected_metrics)
            self.assertEqual(metrics["total_requests"], expected_total)
            self.assertEqual(metrics["hits"] + metrics["misses"], expected_total)
            self.assertGreaterEqual(metrics["execution_time"], 0.0)
            if expected_total > 0:
                self.assertAlmostEqual(metrics["hit_ratio"] + metrics["miss_ratio"], 1.0)
            else:
                self.assertEqual(metrics["hit_ratio"], 0.0)
                self.assertEqual(metrics["miss_ratio"], 0.0)
        self.assertEqual(results["No-Cache"]["hits"], 0)
        self.assertEqual(results["No-Cache"]["misses"], expected_total)

    def test_strong_locality_workload(self):
        trace = ["a", "b", "a", "c", "a", "b"]
        results = evaluate_policies(trace, 2)
        self._assert_valid_results(results, 6)
        self.assertEqual(results["LRU"]["hits"], 2)
        self.assertEqual(results["LRU"]["misses"], 4)
        self.assertAlmostEqual(results["LRU"]["hit_ratio"], 2 / 6)
        self.assertEqual(results["FIFO"]["hits"], 1)
        self.assertEqual(results["FIFO"]["misses"], 5)
        self.assertAlmostEqual(results["FIFO"]["hit_ratio"], 1 / 6)

    def test_cyclic_workload_larger_than_capacity(self):
        trace = ["a", "b", "c", "a", "b", "c"]
        results = evaluate_policies(trace, 2)
        self._assert_valid_results(results, 6)
        self.assertEqual(results["LRU"]["hits"], 0)
        self.assertEqual(results["FIFO"]["hits"], 0)

    def test_mostly_unique_workload(self):
        trace = ["k1", "k2", "k3", "k1", "k4", "k5"]
        results = evaluate_policies(trace, 2)
        self._assert_valid_results(results, 6)
        self.assertEqual(results["LRU"]["hits"], 0)
        self.assertEqual(results["FIFO"]["hits"], 0)

    def test_repeated_requests_workload(self):
        trace = ["x", "x", "x", "x"]
        results = evaluate_policies(trace, 2)
        self._assert_valid_results(results, 4)
        self.assertEqual(results["LRU"]["hits"], 3)
        self.assertEqual(results["LRU"]["misses"], 1)
        self.assertEqual(results["FIFO"]["hits"], 3)
        self.assertEqual(results["FIFO"]["misses"], 1)

    def test_empty_trace(self):
        results = evaluate_policies([], 2)
        self._assert_valid_results(results, 0)

    def test_capacity_one_evaluator(self):
        trace = ["a", "a", "b", "a"]
        results = evaluate_policies(trace, 1)
        self._assert_valid_results(results, 4)
        self.assertEqual(results["LRU"]["hits"], 1)
        self.assertEqual(results["FIFO"]["hits"], 1)

    def test_generator_trace_shared_identically(self):
        trace = (key for key in ["a", "b", "a"])
        results = evaluate_policies(trace, 2)
        self._assert_valid_results(results, 3)
        self.assertEqual(results["LRU"]["hits"], 1)
        self.assertEqual(results["FIFO"]["hits"], 1)

    def test_invalid_capacity_raises(self):
        with self.assertRaises(ValueError):
            evaluate_policies(["a"], 0)


if __name__ == "__main__":
    unittest.main()
