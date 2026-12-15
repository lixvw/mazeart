"""Benchmarks comparing generators and solvers."""
from __future__ import annotations
import time
from .grid import Maze
from .generators import generate_dfs, generate_prim, generate_kruskal
from .solvers import solve_bfs, solve_astar, solve_dijkstra
from mazeart._validation import check_rows, check_seed, check_sizes

GENERATORS = {"DFS": generate_dfs, "Prim": generate_prim, "Kruskal": generate_kruskal}
SOLVERS = {"BFS": solve_bfs, "A*": solve_astar, "Dijkstra": solve_dijkstra}


def count_dead_ends(maze: Maze) -> int:
    """Count dead ends, i.e. cells with exactly one open passage.

    Args:
        maze (Maze): A maze (generated or partially carved).

    Returns:
        int: Number of dead-end cells.

    Raises:
        TypeError: If ``maze`` is not a Maze.

    Examples:
        >>> from mazeart.maze import Maze
        >>> from mazeart.maze.benchmark import count_dead_ends
        >>> maze = Maze(2, 1)
        >>> maze.remove_wall((0, 0), (0, 1))
        >>> count_dead_ends(maze)
        2
    """
    if not isinstance(maze, Maze):
        raise TypeError(f"maze must be a Maze, got {type(maze).__name__}")
    return sum(
        1
        for r in range(maze.height)
        for c in range(maze.width)
        if len(maze.open_neighbors((r, c))) == 1
    )


def compare_generators(sizes=(20, 50, 100), seed: int = 1) -> list[dict]:
    """Time every generator and count dead ends of the resulting mazes.

    Args:
        sizes (Iterable[int]): Side lengths of the square mazes to test.
        seed (int): Seed shared by all runs.

    Returns:
        list[dict]: One row per (size, generator) with keys ``size``,
        ``generator``, ``time_s`` and ``dead_ends``.

    Raises:
        TypeError: If ``sizes`` or ``seed`` has the wrong type.
        ValueError: If ``sizes`` is empty or has an item below 1.

    Examples:
        >>> from mazeart.maze.benchmark import compare_generators
        >>> rows = compare_generators(sizes=(5,), seed=1)
        >>> [r["generator"] for r in rows]
        ['DFS', 'Prim', 'Kruskal']
        >>> sorted(rows[0])
        ['dead_ends', 'generator', 'size', 'time_s']
    """
    check_sizes(sizes)
    check_seed(seed)
    rows = []
    for size in sizes:
        for name, gen in GENERATORS.items():
            maze = Maze(size, size)
            t0 = time.perf_counter()
            gen(maze, seed=seed)
            elapsed = time.perf_counter() - t0
            rows.append({
                "size": f"{size}x{size}",
                "generator": name,
                "time_s": elapsed,
                "dead_ends": count_dead_ends(maze),
            })
    return rows


def compare_solvers(sizes=(20, 50, 100), seed: int = 1) -> list[dict]:
    """Run every solver on a maze from every generator.

    Args:
        sizes (Iterable[int]): Side lengths of the square mazes to test.
        seed (int): Seed shared by all runs.

    Returns:
        list[dict]: One row per (size, generator, solver) with keys ``size``,
        ``maze``, ``solver``, ``visited``, ``path_len`` and ``time_s``.

    Raises:
        TypeError: If ``sizes`` or ``seed`` has the wrong type.
        ValueError: If ``sizes`` is empty or has an item below 1.

    Examples:
        >>> from mazeart.maze.benchmark import compare_solvers
        >>> rows = compare_solvers(sizes=(5,), seed=1)
        >>> len(rows)   # 3 generators x 3 solvers
        9
    """
    check_sizes(sizes)
    check_seed(seed)
    rows = []
    for size in sizes:
        for gname, gen in GENERATORS.items():
            maze = Maze(size, size)
            gen(maze, seed=seed)
            for sname, solve in SOLVERS.items():
                res = solve(maze)
                rows.append({
                    "size": f"{size}x{size}",
                    "maze": gname,
                    "solver": sname,
                    "visited": res.steps,
                    "path_len": len(res.path),
                    "time_s": res.elapsed,
                })
    return rows


def _fmt(value) -> str:
    """Format floats with four decimals, everything else with ``str``."""
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def print_table(rows: list[dict]) -> None:
    """Print rows (a list of dicts with equal keys) as an aligned text table.

    Args:
        rows (list[dict]): Table rows; nothing is printed for an empty list.

    Raises:
        TypeError: If ``rows`` is not a list of dicts.

    Examples:
        >>> from mazeart.maze.benchmark import print_table
        >>> print_table([{"name": "a", "x": 1.5}])  # doctest: +NORMALIZE_WHITESPACE
        name | x
        -----+-------
        a    | 1.5000
    """
    check_rows(rows)
    if not rows:
        return
    cols = list(rows[0])
    widths = {c: max(len(c), *(len(_fmt(r[c])) for r in rows)) for c in cols}
    print(" | ".join(c.ljust(widths[c]) for c in cols))
    print("-+-".join("-" * widths[c] for c in cols))
    for r in rows:
        print(" | ".join(_fmt(r[c]).ljust(widths[c]) for c in cols))


if __name__ == "__main__":
    print("\n=== Генератори ===")
    print_table(compare_generators())
    print("\n=== Розв'язувачі ===")
    print_table(compare_solvers())
