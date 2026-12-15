"""Maze solvers: BFS, A* and Dijkstra."""
from __future__ import annotations
import heapq
import time

import numpy as np
from collections import deque
from dataclasses import dataclass, field
from .grid import Maze, Cell


def _check_maze(maze: object) -> None:
    """Raise TypeError unless ``maze`` is a Maze."""
    if not isinstance(maze, Maze):
        raise TypeError(f"maze must be a Maze, got {type(maze).__name__}")


@dataclass
class SolveResult:
    """Outcome of a solver run.

    Attributes:
        path (list[tuple[int, int]]): Cells from start to end (empty if unsolvable).
        visited (list[tuple[int, int]]): Cells in the order they were expanded.
        steps (int): Number of expanded cells.
        elapsed (float): Run time in seconds.

    Examples:
        >>> from mazeart.maze import SolveResult
        >>> SolveResult().steps
        0
    """
    path: list[Cell] = field(default_factory=list)      # start -> end
    visited: list[Cell] = field(default_factory=list)   # expansion order (for animation)
    steps: int = 0
    elapsed: float = 0.0                                # seconds


def _reconstruct(came_from: dict, end: Cell) -> list[Cell]:
    """Rebuild the start-to-``end`` path from a ``came_from`` map."""
    path = [end]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return path[::-1]


def solve_bfs(maze: Maze) -> SolveResult:
    """Solve a maze with breadth-first search (shortest path by edge count).

    Args:
        maze (Maze): A generated maze.

    Returns:
        SolveResult: Path from ``maze.start`` to ``maze.end`` and search statistics.

    Raises:
        TypeError: If ``maze`` is not a Maze.

    Examples:
        >>> from mazeart.maze import Maze, generate_dfs, solve_bfs
        >>> maze = Maze(5, 5)
        >>> _ = generate_dfs(maze, seed=1)
        >>> result = solve_bfs(maze)
        >>> result.path[0], result.path[-1]
        ((0, 0), (4, 4))
        >>> len(result.path)
        13
    """
    _check_maze(maze)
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
    """Solve a maze with A* using the Manhattan-distance heuristic.

    Args:
        maze (Maze): A generated maze.

    Returns:
        SolveResult: Path from ``maze.start`` to ``maze.end`` and search statistics.

    Raises:
        TypeError: If ``maze`` is not a Maze.

    Examples:
        >>> from mazeart.maze import Maze, generate_dfs, solve_astar, solve_bfs
        >>> maze = Maze(5, 5)
        >>> _ = generate_dfs(maze, seed=1)
        >>> len(solve_astar(maze).path) == len(solve_bfs(maze).path)
        True
    """
    _check_maze(maze)
    t0 = time.perf_counter()
    start, end = maze.start, maze.end

    def h(c: Cell) -> int:  # Manhattan distance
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


def solve_dijkstra(maze: Maze, cost: np.ndarray | None = None) -> SolveResult:
    """Solve a maze with Dijkstra's algorithm.

    Args:
        maze (Maze): A generated maze.
        cost (numpy.ndarray | None): Optional ``(height, width)`` array with the
            cost of entering each cell; defaults to 1 everywhere.

    Returns:
        SolveResult: Cheapest path from ``maze.start`` to ``maze.end``.

    Raises:
        TypeError: If ``maze`` is not a Maze or ``cost`` is not an array.
        ValueError: If ``cost`` has the wrong shape or contains negative or
            non-finite values.

    Examples:
        >>> from mazeart.maze import Maze, generate_dfs, solve_dijkstra
        >>> maze = Maze(5, 5)
        >>> _ = generate_dfs(maze, seed=1)
        >>> len(solve_dijkstra(maze).path)
        13
    """
    _check_maze(maze)
    if cost is not None:
        if not isinstance(cost, np.ndarray):
            raise TypeError(f"cost must be a numpy array or None, got {type(cost).__name__}")
        if cost.shape != (maze.height, maze.width):
            raise ValueError(
                f"cost must have shape {(maze.height, maze.width)}, got {cost.shape}")
        if not np.issubdtype(cost.dtype, np.number) or not np.all(np.isfinite(cost)) or (cost < 0).any():
            raise ValueError("cost must contain only finite non-negative numbers")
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
