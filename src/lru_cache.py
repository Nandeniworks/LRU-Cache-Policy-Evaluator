from src.doubly_linked_list import DoublyLinkedList, Node


class LRUCache:
    def __init__(self, capacity):
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("Capacity must be a positive integer.")
        self.capacity = capacity
        self.cache = {}
        self.order = DoublyLinkedList()

    def get(self, key):
        if key not in self.cache:
            return None
        node = self.cache[key]
        self.order.move_to_mru(node)
        return node.data[1]

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.order.move_to_mru(node)
            return

        if len(self.cache) >= self.capacity:
            lru_node = self.order.remove_lru()
            del self.cache[lru_node.data[0]]

        node = Node((key, value))
        self.order.add_to_mru(node)
        self.cache[key] = node
