from __future__ import annotations
import time
from .grid import Maze
from .generators import generate_dfs, generate_prim, generate_kruskal
from .solvers import solve_bfs, solve_astar, solve_dijkstra

GENERATORS = {"DFS": generate_dfs, "Prim": generate_prim, "Kruskal": generate_kruskal}
SOLVERS = {"BFS": solve_bfs, "A*": solve_astar, "Dijkstra": solve_dijkstra}


def count_dead_ends(maze: Maze) -> int:
    """Тупик: клітинка рівно з одним відкритим проходом."""
    return sum(
        1
        for r in range(maze.height)
        for c in range(maze.width)
        if len(maze.open_neighbors((r, c))) == 1
    )


def compare_generators(sizes=(20, 50, 100), seed: int = 1) -> list[dict]:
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
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def print_table(rows: list[dict]) -> None:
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
