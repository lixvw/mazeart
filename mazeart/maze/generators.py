from __future__ import annotations
import heapq
import random
from .grid import Maze, Cell

Step = tuple[Cell, Cell]


def generate_dfs(maze: Maze, weights=None, seed: int | None = None) -> list[Step]:
    """Recursive backtracker (ітеративна версія зі стеком)."""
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
    """Randomized Prim: росте від старту, беручи «найдешевше» ребро з межі."""
    rng = random.Random(seed)

    def priority(cell: Cell) -> float:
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
    """Системи неперетинних множин зі стисненням шляхів."""

    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        """Об'єднує множини. True, якщо вони були різні."""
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
    """Randomized Kruskal: перебирає стіни у випадковому (зсунутому вагами) порядку."""
    rng = random.Random(seed)
    w, h = maze.width, maze.height

    edges: list[tuple[float, Cell, Cell]] = []
    for r in range(h):
        for c in range(w):
            for b in ((r, c + 1), (r + 1, c)):
                if maze.in_bounds(b):
                    a = (r, c)
                    bias = 0.0 if weights is None else (float(weights[a]) + float(weights[b])) / 2
                    edges.append((rng.random() + bias, a, b))
    edges.sort()

    uf = UnionFind(w * h)
    steps: list[Step] = []
    for _, a, b in edges:
        if uf.union(a[0] * w + a[1], b[0] * w + b[1]):
            maze.remove_wall(a, b)
            steps.append((a, b))
    return steps
