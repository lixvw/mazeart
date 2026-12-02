from __future__ import annotations
from dataclasses import dataclass, field
from .grid import Maze, Cell


@dataclass
class SolveResult:
    path: list[Cell] = field(default_factory=list)      # шлях старт -> фініш
    visited: list[Cell] = field(default_factory=list)   # порядок відвідування (для анімації)
    steps: int = 0
    elapsed: float = 0.0                                # секунди


def solve_bfs(maze: Maze) -> SolveResult:
    raise NotImplementedError


def solve_astar(maze: Maze) -> SolveResult:
    raise NotImplementedError