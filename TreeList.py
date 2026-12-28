"""Part A starter for the AVL tree list assignment.

Use Python 3.15.2. Complete the constructors and implement each method
marked with pass. Keep the supplied method
signatures and fields. You may add helper methods and fields.
"""

# username1 - university username of the first student
# id1       - ID number of the first student
# name1     - full name of the first student
# username2 - university username of the second student, if applicable
# id2       - ID number of the second student, if applicable
# name2     - full name of the second student, if applicable


class AVLNode:
    """A real AVL node or the shared virtual node."""

    def __init__(self, value: str | None, virtual_node: "AVLNode | None" = None):
        """Store value and initialize the node's links, height, and size."""
        self.value = value
        self.parent: "AVLNode | None" = None

        if value is not None:
            self.left = virtual_node
            self.right = virtual_node
            self.height = 0
            self.size = 1
        else:
            self.left = None
            self.right = None
            self.height = -1
            self.size = 0

    def is_real_node(self) -> bool:
        """Return True for a real node and False for the virtual node."""
        return self.value is not None


class TreeList:
    """A zero-indexed list backed by an AVL tree.

    Eager trees maintain every subtree size. Lazy trees may leave the stored
    sizes on the left spine stale and use the finger methods for indexed
    retrieval and insertion.
    """

    def __init__(self, is_lazy: bool):
        """Initialize an empty tree with one shared virtual node."""
        # is_lazy is True for a lazy tree and False for an eager (not lazy) tree.
        self.is_lazy = is_lazy
        self.virtual = AVLNode(None)
        self.root: AVLNode | None = None
        self.first_node: AVLNode | None = None
        self.last_node: AVLNode | None = None
        self.size = 0

    def length(self) -> int:
        """Return the number of items."""
        return self.size

    def retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time), searching from the root.

        For an invalid index, return None as the node and count the path
        through the virtual gap. An empty tree has search_time 1.
        """
        if self.root is None or not self.root.is_real_node():
            return None, 1

        curr = self.root
        search_time = 1

        while curr.is_real_node():
            left_size = curr.left.size
            if i == left_size:
                return curr, search_time
            elif i < left_size:
                curr = curr.left
            else:
                i -= left_size + 1
                curr = curr.right
            search_time += 1

        return None, search_time

    def finger_retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time) for index i starting from first_node."""
        if self.root is None or not self.root.is_real_node():
            return None, 1

        if i < 0:
            return None, 2

        curr = self.first_node
        search_time = 1
        left_size = 0

        while curr.parent is not None and i >= left_size + 1 + curr.right.size:
            left_size += 1 + curr.right.size
            curr = curr.parent
            search_time += 1

        if i == left_size:
            return curr, search_time

        i -= left_size + 1
        curr = curr.right
        search_time += 1

        while curr.is_real_node():
            l_size = curr.left.size
            if i == l_size:
                return curr, search_time
            if i < l_size:
                curr = curr.left
            else:
                i -= l_size + 1
                curr = curr.right
            search_time += 1

        return None, search_time

    def insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the root.

        Return (node, search_time, rotations, upwards_traversals, size_updates).
        The node in the result is the newly inserted node.
        """
        new_node = self._create_node(s)

        if self.root is None:
            self.root = new_node
            self.first_node = new_node
            self.last_node = new_node
            self.size = 1
            return (new_node, 1, 0, 0, 0)

        orig_i = i
        curr = self.root
        nodes_visited = 1

        if i == self.size:
            while curr.right.is_real_node():
                curr = curr.right
                nodes_visited += 1
            curr.right = new_node
            new_node.parent = curr
            self.last_node = new_node
        else:
            while True:
                left_size = curr.left.size
                if i == left_size:
                    break
                elif i < left_size:
                    curr = curr.left
                else:
                    i -= left_size + 1
                    curr = curr.right
                nodes_visited += 1

            if not curr.left.is_real_node():
                curr.left = new_node
                new_node.parent = curr
            else:
                curr = curr.left
                nodes_visited += 1
                while curr.right.is_real_node():
                    curr = curr.right
                    nodes_visited += 1
                curr.right = new_node
                new_node.parent = curr

            if orig_i == 0:
                self.first_node = new_node

        self.size += 1
        search_time = nodes_visited + 1

        rotations = 0
        upwards_traversals = 0
        size_updates = 0

        curr = new_node.parent
        while curr is not None:
            old_height = curr.height
            self._update_node(curr)
            bf = self._get_bf(curr)

            if abs(bf) < 2:
                if curr.height == old_height:
                    curr = curr.parent
                    break
                else:
                    upwards_traversals += 1
                    curr = curr.parent
            else:
                if bf == 2:
                    if self._get_bf(curr.left) < 0:
                        self._rotate_left(curr.left)
                        new_subroot = self._rotate_right(curr)
                        rotations += 2
                    else:
                        new_subroot = self._rotate_right(curr)
                        rotations += 1
                else:  # bf == -2
                    if self._get_bf(curr.right) > 0:
                        self._rotate_right(curr.right)
                        new_subroot = self._rotate_left(curr)
                        rotations += 2
                    else:
                        new_subroot = self._rotate_left(curr)
                        rotations += 1

                curr = new_subroot.parent
                break

        while curr is not None:
            curr.size = 1 + curr.left.size + curr.right.size
            size_updates += 1
            curr = curr.parent

        return (new_node, search_time, rotations, upwards_traversals, size_updates)

    def finger_insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert s at index i starting from first_node."""
        new_node = self._create_node(s)

        if self.root is None:
            self.root = new_node
            self.first_node = new_node
            self.last_node = new_node
            self.size = 1
            return new_node, 1, 0, 0, 0

        orig_i = i
        search_time = 1
        spine_node = None

        if i == 0:
            curr = self.first_node
            curr.left = new_node
            new_node.parent = curr
            self.first_node = new_node
            start_node = curr
            search_time += 1
        else:
            curr = self.first_node
            left_size = 0

            while curr.parent is not None and i > left_size + 1 + curr.right.size:
                left_size += 1 + curr.right.size
                curr = curr.parent
                search_time += 1

            spine_node = curr
            rel_i = i - (left_size + 1)

            if not curr.right.is_real_node():
                curr.right = new_node
                new_node.parent = curr
                start_node = curr
                search_time += 1
            else:
                curr = curr.right
                search_time += 1
                while True:
                    l_size = curr.left.size
                    if rel_i <= l_size:
                        if not curr.left.is_real_node():
                            curr.left = new_node
                            new_node.parent = curr
                            start_node = curr
                            search_time += 1
                            break
                        curr = curr.left
                    else:
                        rel_i -= l_size + 1
                        if not curr.right.is_real_node():
                            curr.right = new_node
                            new_node.parent = curr
                            start_node = curr
                            search_time += 1
                            break
                        curr = curr.right
                    search_time += 1

        if orig_i == self.size:
            self.last_node = new_node

        self.size += 1
        rotations, upwards_traversals, size_updates = self._rebalance_finger(
            start_node, spine_node
        )
        return new_node, search_time, rotations, upwards_traversals, size_updates

    def _rebalance_finger(
        self, start_node: AVLNode, spine_node: AVLNode | None
    ) -> tuple[int, int, int]:
        """Rebalance and update sizes upwards, respecting is_lazy."""
        rotations = 0
        upwards_traversals = 0
        size_updates = 0
        on_left_spine = spine_node is None

        curr = start_node
        while curr is not None:
            if curr is spine_node:
                on_left_spine = True

            old_height = curr.height
            curr.height = 1 + max(curr.left.height, curr.right.height)
            if not (self.is_lazy and on_left_spine):
                curr.size = 1 + curr.left.size + curr.right.size

            bf = self._get_bf(curr)

            if abs(bf) < 2:
                if curr.height == old_height:
                    curr = curr.parent
                    break
                upwards_traversals += 1
                curr = curr.parent
            else:
                if bf == 2:
                    if self._get_bf(curr.left) < 0:
                        self._rotate_left(curr.left)
                        new_subroot = self._rotate_right(curr)
                        rotations += 2
                    else:
                        new_subroot = self._rotate_right(curr)
                        rotations += 1
                else:
                    if self._get_bf(curr.right) > 0:
                        self._rotate_right(curr.right)
                        new_subroot = self._rotate_left(curr)
                        rotations += 2
                    else:
                        new_subroot = self._rotate_left(curr)
                        rotations += 1

                curr = new_subroot.parent
                break

        while curr is not None:
            if curr is spine_node:
                on_left_spine = True
            if self.is_lazy and on_left_spine:
                break
            curr.size = 1 + curr.left.size + curr.right.size
            size_updates += 1
            curr = curr.parent

        return rotations, upwards_traversals, size_updates

    def delete(self, x: AVLNode):
        """Delete the given node by reference."""
        if x is None or not x.is_real_node() or self.root is None:
            return
        if x is not self.root and x.parent is None:
            return

        if self.size == 1:
            if x is not self.root:
                return
            self.root = None
            self.first_node = None
            self.last_node = None
            self.size = 0
            x.parent = None
            x.left = self.virtual
            x.right = self.virtual
            x.height = 0
            x.size = 1
            return

        if x is self.first_node:
            if x.right.is_real_node():
                self.first_node = self._min_node(x.right)
            else:
                self.first_node = x.parent

        if x is self.last_node:
            if x.left.is_real_node():
                self.last_node = self._max_node(x.left)
            else:
                self.last_node = x.parent

        has_left = x.left.is_real_node()
        has_right = x.right.is_real_node()

        if not has_left and not has_right:
            rebalance_start = x.parent
            self._replace_child(x.parent, x, self.virtual)
        elif not has_left:
            rebalance_start = x.parent
            self._replace_child(x.parent, x, x.right)
        elif not has_right:
            rebalance_start = x.parent
            self._replace_child(x.parent, x, x.left)
        else:
            s = self._min_node(x.right)
            if s is x.right:
                self._replace_child(x.parent, x, s)
                s.left = x.left
                x.left.parent = s
                rebalance_start = s
            else:
                s_parent = s.parent
                self._replace_child(s_parent, s, s.right)
                self._replace_child(x.parent, x, s)
                s.left = x.left
                x.left.parent = s
                s.right = x.right
                x.right.parent = s
                rebalance_start = s_parent

        x.parent = None
        x.left = self.virtual
        x.right = self.virtual
        x.height = 0
        x.size = 1

        self.size -= 1
        self._rebalance_delete(rebalance_start)

    def _min_node(self, node: AVLNode) -> AVLNode:
        """Return the leftmost real node in the subtree rooted at node."""
        curr = node
        while curr.left.is_real_node():
            curr = curr.left
        return curr

    def _max_node(self, node: AVLNode) -> AVLNode:
        """Return the rightmost real node in the subtree rooted at node."""
        curr = node
        while curr.right.is_real_node():
            curr = curr.right
        return curr

    def _replace_child(
        self, parent: AVLNode | None, old_child: AVLNode, new_child: AVLNode
    ) -> None:
        """Replace old_child with new_child under parent (or update root)."""
        if parent is None:
            self.root = new_child if new_child.is_real_node() else None
        elif parent.left is old_child:
            parent.left = new_child
        else:
            parent.right = new_child

        if new_child.is_real_node():
            new_child.parent = parent

    def _rebalance_delete(self, start_node: AVLNode | None) -> None:
        """Rebalance AVL tree and update height/size from start_node up to root."""
        curr = start_node
        while curr is not None:
            self._update_node(curr)
            bf = self._get_bf(curr)

            if bf == 2:
                if self._get_bf(curr.left) < 0:
                    self._rotate_left(curr.left)
                curr = self._rotate_right(curr)
            elif bf == -2:
                if self._get_bf(curr.right) > 0:
                    self._rotate_right(curr.right)
                curr = self._rotate_left(curr)

            curr = curr.parent

    def list_to_array(self) -> list[str]:
        """Return values in index order."""
        result: list[str] = []
        if self.root is None or not self.root.is_real_node():
            return result

        stack: list[AVLNode] = []
        curr = self.root

        while (curr is not None and curr.is_real_node()) or stack:
            while curr is not None and curr.is_real_node():
                stack.append(curr)
                curr = curr.left
            curr = stack.pop()
            result.append(curr.value)
            curr = curr.right

        return result

    def first(self) -> AVLNode | None:
        """Return the first node, or None if empty."""
        return self.first_node

    def last(self) -> AVLNode | None:
        """Return the last node, or None if empty."""
        return self.last_node

    def get_root(self) -> AVLNode | None:
        """return the root of the tree"""
        return self.root

    def get_height(self) -> int:
        """Return the tree height, or -1 if empty."""
        if self.root is None or not self.root.is_real_node():
            return -1
        return self.root.height

    def search(self, val: str) -> int:
        """Return the first index containing val, or -1 if absent."""
        if self.root is None:
            return -1

        stack = []
        curr = self.root
        index = 0

        while stack or curr.is_real_node():
            while curr.is_real_node():
                stack.append(curr)
                curr = curr.left

            curr = stack.pop()
            if curr.value == val:
                return index
            index += 1
            curr = curr.right

        return -1

    def _create_node(self, value: str) -> AVLNode:
        """Create a new real node whose children point to the shared virtual node."""
        node = AVLNode(value)
        node.left = self.virtual
        node.right = self.virtual
        return node

    def _update_node(self, node: AVLNode) -> None:
        """Update height and size of a real node based on its children."""
        if node is None or not node.is_real_node():
            return
        node.height = 1 + max(node.left.height, node.right.height)
        node.size = 1 + node.left.size + node.right.size

    def _get_bf(self, node: AVLNode) -> int:
        """Return the balance factor (left height - right height) of a node."""
        if node is None or not node.is_real_node():
            return 0
        return node.left.height - node.right.height

    def _rotate_right(self, y: AVLNode) -> AVLNode:
        """Perform a right rotation around y and return the new subtree root (x)."""
        x = y.left
        b = x.right

        x.right = y
        y.left = b

        x.parent = y.parent
        y.parent = x
        if b.is_real_node():
            b.parent = y

        if x.parent is None:
            self.root = x
        elif x.parent.left is y:
            x.parent.left = x
        else:
            x.parent.right = x

        self._update_node(y)
        self._update_node(x)
        return x

    def _rotate_left(self, x: AVLNode) -> AVLNode:
        """Perform a left rotation around x and return the new subtree root (y)."""
        y = x.right
        b = y.left

        y.left = x
        x.right = b

        y.parent = x.parent
        x.parent = y
        if b.is_real_node():
            b.parent = x

        if y.parent is None:
            self.root = y
        elif y.parent.left is x:
            y.parent.left = y
        else:
            y.parent.right = y

        self._update_node(x)
        self._update_node(y)
        return y
