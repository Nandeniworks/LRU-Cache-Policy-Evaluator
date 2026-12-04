class Node:
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.head = Node(None)
        self.tail = Node(None)
        self.head.next = self.tail
        self.tail.prev = self.head

    def add_to_mru(self, node):
        """Add an unlinked node at the most-recently-used end."""
        node.prev = self.tail.prev
        node.next = self.tail
        self.tail.prev.next = node
        self.tail.prev = node

    def move_to_mru(self, node):
        """Move a linked node to the most-recently-used end."""
        node.prev.next = node.next
        node.next.prev = node.prev
        self.add_to_mru(node)

    def remove_lru(self):
        """Remove and return the least-recently-used node, or None."""
        node = self.head.next
        if node is self.tail:
            return None
        node.next.prev = self.head
        self.head.next = node.next
        node.prev = node.next = None
        return node
