from __future__ import annotations
from .grid import Maze, Cell


def generate_dfs(maze: Maze, weights=None, seed: int | None = None) -> list[tuple[Cell, Cell]]:
    """Повертає список (a, b): які стіни прибирали по черзі."""
    raise NotImplementedError


def generate_prim(maze: Maze, weights=None, seed: int | None = None) -> list[tuple[Cell, Cell]]:
    raise NotImplementedError