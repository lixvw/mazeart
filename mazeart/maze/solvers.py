from __future__ import annotations
import heapq
import time
from collections import deque
from dataclasses import dataclass, field
from .grid import Maze, Cell


@dataclass
class SolveResult:
    path: list[Cell] = field(default_factory=list)      # шлях старт -> фініш
    visited: list[Cell] = field(default_factory=list)   # порядок відвідування (для анімації)
    steps: int = 0
    elapsed: float = 0.0                                # секунди


def _reconstruct(came_from: dict, end: Cell) -> list[Cell]:
    path = [end]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return path[::-1]


def solve_bfs(maze: Maze) -> SolveResult:
    t0 = time.perf_counter()
    start, end = maze.start, maze.end
    came_from: dict = {start: None}
    queue = deque([start])
    visited: list[Cell] = []
    while queue:
        cell = queue.popleft()
        visited.append(cell)
        if cell == end:
            break
        for n in maze.open_neighbors(cell):
            if n not in came_from:
                came_from[n] = cell
                queue.append(n)
    path = _reconstruct(came_from, end) if end in came_from else []
    return SolveResult(path, visited, len(visited), time.perf_counter() - t0)


def solve_astar(maze: Maze) -> SolveResult:
    t0 = time.perf_counter()
    start, end = maze.start, maze.end

    def h(c: Cell) -> int:  # манхеттенська відстань
        return abs(c[0] - end[0]) + abs(c[1] - end[1])

    came_from: dict = {start: None}
    g = {start: 0}
    heap = [(h(start), start)]
    closed: set[Cell] = set()
    visited: list[Cell] = []
    while heap:
        _, cell = heapq.heappop(heap)
        if cell in closed:
            continue
        closed.add(cell)
        visited.append(cell)
        if cell == end:
            break
        for n in maze.open_neighbors(cell):
            ng = g[cell] + 1
            if n not in g or ng < g[n]:
                g[n] = ng
                came_from[n] = cell
                heapq.heappush(heap, (ng + h(n), n))
    path = _reconstruct(came_from, end) if end in came_from else []
    return SolveResult(path, visited, len(visited), time.perf_counter() - t0)


def solve_dijkstra(maze: Maze, cost=None) -> SolveResult:
    """Дейкстра. cost: масив (height, width) з ціною входу в клітинку; за замовчуванням 1."""
    t0 = time.perf_counter()
    start, end = maze.start, maze.end

    def step_cost(c: Cell) -> float:
        return 1.0 if cost is None else float(cost[c])

    came_from: dict = {start: None}
    dist = {start: 0.0}
    heap = [(0.0, start)]
    done: set[Cell] = set()
    visited: list[Cell] = []
    while heap:
        d, cell = heapq.heappop(heap)
        if cell in done:
            continue
        done.add(cell)
        visited.append(cell)
        if cell == end:
            break
        for n in maze.open_neighbors(cell):
            nd = d + step_cost(n)
            if n not in dist or nd < dist[n]:
                dist[n] = nd
                came_from[n] = cell
                heapq.heappush(heap, (nd, n))
    path = _reconstruct(came_from, end) if end in came_from else []
    return SolveResult(path, visited, len(visited), time.perf_counter() - t0)
