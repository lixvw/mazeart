"""Maze generation algorithms: DFS, Prim and Kruskal."""
from __future__ import annotations

import heapq
import random

import numpy as np

from .grid import Cell, Maze, _is_int

Step = tuple[Cell, Cell]


def _validate(maze, weights, seed):
    """Check generator arguments and return ``(weights array or None, seed)``."""
    if not isinstance(maze, Maze):
        raise TypeError("maze must be a Maze instance")
    if seed is not None and not _is_int(seed):
        raise TypeError("seed must be an integer or None")
    seed = None if seed is None else int(seed)
    if weights is None:
        return None, seed
    try:
        array = np.asarray(weights, dtype=float)
    except (TypeError, ValueError) as exc:
        raise TypeError("weights must be a numeric array") from exc
    if array.shape != (maze.height, maze.width):
        raise ValueError(
            f"weights must have shape {(maze.height, maze.width)}, got {array.shape}"
        )
    if not np.all(np.isfinite(array)):
        raise ValueError("weights must be finite numbers")
    if array.min() < -1e-9 or array.max() > 1 + 1e-9:
        raise ValueError("weights must lie in the range [0, 1]")
    return array, seed


def generate_dfs(maze: Maze, weights=None, seed: int | None = None) -> list[Step]:
    """Carve a perfect maze with an iterative depth-first search.

    The search walks deep into the grid and backtracks at dead ends, which
    gives long winding corridors with few dead ends.

    Args:
        maze: A maze whose walls are all in place.
        weights: Optional array of shape ``(height, width)`` with values in
            ``[0, 1]``. Cells with smaller weights are visited earlier.
        seed: Optional integer that makes the result reproducible.

    Returns:
        The removed walls in order, as ``(cell_a, cell_b)`` pairs.

    Raises:
        TypeError: If ``maze`` is not a ``Maze``, ``seed`` is not an integer or
            ``weights`` is not numeric.
        ValueError: If ``weights`` has a wrong shape or values outside ``[0, 1]``.

    Example:
        >>> maze = Maze(4, 3)
        >>> steps = generate_dfs(maze, seed=1)
        >>> len(steps)
        11
    """
    weights, seed = _validate(maze, weights, seed)
    rng = random.Random(seed)
    visited = {maze.start}
    stack = [maze.start]
    steps: list[Step] = []
    while stack:
        cell = stack[-1]
        options = [n for n in maze.neighbors(cell) if n not in visited]
        if not options:
            stack.pop()
            continue
        if weights is None:
            nxt = rng.choice(options)
        else:
            nxt = min(options, key=lambda n: float(weights[n]) + rng.random() * 0.5)
        maze.remove_wall(cell, nxt)
        steps.append((cell, nxt))
        visited.add(nxt)
        stack.append(nxt)
    return steps


def generate_prim(maze: Maze, weights=None, seed: int | None = None) -> list[Step]:
    """Carve a perfect maze with randomized Prim's algorithm.

    The maze grows from the start cell. At every step the cheapest edge of the
    frontier (taken from a heap) is opened, which gives many short branches.

    Args:
        maze: A maze whose walls are all in place.
        weights: Optional array of shape ``(height, width)`` with values in
            ``[0, 1]``. Cells with smaller weights are attached earlier.
        seed: Optional integer that makes the result reproducible.

    Returns:
        The removed walls in order, as ``(cell_a, cell_b)`` pairs.

    Raises:
        TypeError: If ``maze`` is not a ``Maze``, ``seed`` is not an integer or
            ``weights`` is not numeric.
        ValueError: If ``weights`` has a wrong shape or values outside ``[0, 1]``.

    Example:
        >>> maze = Maze(4, 3)
        >>> len(generate_prim(maze, seed=1))
        11
    """
    weights, seed = _validate(maze, weights, seed)
    rng = random.Random(seed)

    def priority(cell: Cell) -> float:
        """Random priority shifted by the weight of the cell."""
        w = 0.0 if weights is None else float(weights[cell])
        return rng.random() + w

    visited = {maze.start}
    frontier: list[tuple[float, Cell, Cell]] = []
    for n in maze.neighbors(maze.start):
        heapq.heappush(frontier, (priority(n), maze.start, n))
    steps: list[Step] = []
    while frontier:
        _, a, b = heapq.heappop(frontier)
        if b in visited:
            continue
        maze.remove_wall(a, b)
        steps.append((a, b))
        visited.add(b)
        for n in maze.neighbors(b):
            if n not in visited:
                heapq.heappush(frontier, (priority(n), b, n))
    return steps


class UnionFind:
    """Disjoint-set union with path compression and union by rank.

    It answers "are these two elements connected?" in almost constant time and
    is used by Kruskal's algorithm.

    Example:
        >>> uf = UnionFind(3)
        >>> uf.union(0, 1)
        True
        >>> uf.union(0, 1)
        False
        >>> uf.find(0) == uf.find(1)
        True
    """

    def __init__(self, n: int) -> None:
        """Create ``n`` separate sets numbered from 0 to ``n - 1``.

        Args:
            n: Number of elements, an integer of at least 1.

        Raises:
            TypeError: If ``n`` is not an integer.
            ValueError: If ``n`` is smaller than 1.

        Example:
            >>> len(UnionFind(5).parent)
            5
        """
        if not _is_int(n):
            raise TypeError("n must be an integer")
        if n < 1:
            raise ValueError("n must be at least 1")
        self.parent = list(range(n))
        self.rank = [0] * n

    def _check(self, x: object) -> int:
        """Validate an element index and return it as an int."""
        if not _is_int(x):
            raise TypeError("element must be an integer")
        if not 0 <= x < len(self.parent):
            raise ValueError(f"element {x} is out of range")
        return int(x)

    def find(self, x: int) -> int:
        """Return the representative of the set that contains ``x``.

        Args:
            x: Element index.

        Returns:
            The root element of the set.

        Raises:
            TypeError: If ``x`` is not an integer.
            ValueError: If ``x`` is out of range.

        Example:
            >>> UnionFind(3).find(2)
            2
        """
        x = self._check(x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        """Merge the sets that contain ``a`` and ``b``.

        Args:
            a: First element index.
            b: Second element index.

        Returns:
            True if the sets were different and have been merged, otherwise False.

        Raises:
            TypeError: If an index is not an integer.
            ValueError: If an index is out of range.

        Example:
            >>> uf = UnionFind(4)
            >>> uf.union(0, 3)
            True
        """
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def generate_kruskal(maze: Maze, weights=None, seed: int | None = None) -> list[Step]:
    """Carve a perfect maze with randomized Kruskal's algorithm.

    All walls are considered in random order, and a wall is removed only if it
    joins two regions that are not connected yet (checked with ``UnionFind``).

    Args:
        maze: A maze whose walls are all in place.
        weights: Optional array of shape ``(height, width)`` with values in
            ``[0, 1]``. Walls between cells with smaller weights are removed earlier.
        seed: Optional integer that makes the result reproducible.

    Returns:
        The removed walls in order, as ``(cell_a, cell_b)`` pairs.

    Raises:
        TypeError: If ``maze`` is not a ``Maze``, ``seed`` is not an integer or
            ``weights`` is not numeric.
        ValueError: If ``weights`` has a wrong shape or values outside ``[0, 1]``.

    Example:
        >>> maze = Maze(4, 3)
        >>> len(generate_kruskal(maze, seed=1))
        11
    """
    weights, seed = _validate(maze, weights, seed)
    rng = random.Random(seed)
    w, h = maze.width, maze.height

    edges: list[tuple[float, Cell, Cell]] = []
    for r in range(h):
        for c in range(w):
            for b in ((r, c + 1), (r + 1, c)):
                if maze.in_bounds(b):
                    a = (r, c)
                    bias = (
                        0.0 if weights is None
                        else (float(weights[a]) + float(weights[b])) / 2
                    )
                    edges.append((rng.random() + bias, a, b))
    edges.sort()

    uf = UnionFind(w * h)
    steps: list[Step] = []
    for _, a, b in edges:
        if uf.union(a[0] * w + a[1], b[0] * w + b[1]):
            maze.remove_wall(a, b)
            steps.append((a, b))
    return steps
