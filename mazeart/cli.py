"""Командний рядок MazeArt: mazeart generate / mazeart solve."""
from __future__ import annotations

import argparse
from typing import Callable

from mazeart.maze import (
    Maze,
    generate_dfs, generate_prim, generate_kruskal,
    solve_bfs, solve_astar, solve_dijkstra,
)
from mazeart.art.render import array_to_image, save_png, draw_path, render_poster
from mazeart.art.animate import animate_generation
from mazeart.art.solve_anim import animate_solve

GENERATORS = {"dfs": generate_dfs, "prim": generate_prim, "kruskal": generate_kruskal}
SOLVERS = {"bfs": solve_bfs, "astar": solve_astar, "dijkstra": solve_dijkstra}
SOLVER_LABELS = {"bfs": "BFS", "astar": "A*", "dijkstra": "Dijkstra"}


def _int_at_least(minimum: int) -> Callable[[str], int]:
    """Робить перевірку для argparse: ціле число не менше minimum."""
    def parse(text: str) -> int:
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"'{text}' не є цілим числом")
        if value < minimum:
            raise argparse.ArgumentTypeError(f"значення має бути не менше {minimum}")
        return value
    return parse


def _add_maze_options(parser: argparse.ArgumentParser) -> None:
    """Параметри, спільні для generate і solve."""
    parser.add_argument("--width", type=_int_at_least(2), default=25,
                        help="ширина лабіринту в клітинках (за замовчуванням 25)")
    parser.add_argument("--height", type=_int_at_least(2), default=25,
                        help="висота лабіринту в клітинках (за замовчуванням 25)")
    parser.add_argument("--algorithm", choices=sorted(GENERATORS), default="dfs",
                        help="алгоритм генерації")
    parser.add_argument("--seed", type=int, default=None,
                        help="число для відтворюваності результату")
    parser.add_argument("--scale", type=_int_at_least(1), default=12,
                        help="розмір однієї точки в пікселях")


def build_parser() -> argparse.ArgumentParser:
    """Створює розбирач аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        prog="mazeart",
        description="Генерація, розв'язування та візуалізація лабіринтів.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="згенерувати лабіринт")
    _add_maze_options(gen)
    gen.add_argument("--output", default="out/maze.png", help="куди зберегти PNG")
    gen.add_argument("--gif", default=None, help="зберегти GIF створення лабіринту")
    gen.set_defaults(func=cmd_generate)

    sol = sub.add_parser("solve", help="згенерувати та розв'язати лабіринт")
    _add_maze_options(sol)
    sol.add_argument("--solver", choices=sorted(SOLVERS), default="astar",
                     help="алгоритм розв'язування")
    sol.add_argument("--output", default="out/solved.png",
                     help="куди зберегти PNG зі шляхом")
    sol.add_argument("--poster", default=None, help="зберегти постер зі статистикою")
    sol.add_argument("--gif", default=None, help="зберегти GIF розв'язування")
    sol.set_defaults(func=cmd_solve)
    return parser


def _build_maze(args: argparse.Namespace):
    """Створює лабіринт і повертає його разом зі списком кроків генератора."""
    maze = Maze(args.width, args.height)
    steps = GENERATORS[args.algorithm](maze, seed=args.seed)
    return maze, steps


def cmd_generate(args: argparse.Namespace) -> int:
    maze, steps = _build_maze(args)
    img = array_to_image(maze.to_array(), scale=args.scale)
    print(f"Лабіринт збережено: {save_png(img, args.output)}")
    if args.gif:
        print(f"GIF збережено: {animate_generation(maze, steps, args.gif, scale=args.scale)}")
    return 0


def cmd_solve(args: argparse.Namespace) -> int:
    maze, _ = _build_maze(args)
    result = SOLVERS[args.solver](maze)
    img = draw_path(maze.to_array(), result.path, scale=args.scale)
    print(f"Розв'язок збережено: {save_png(img, args.output)}")
    print(f"Довжина шляху: {len(result.path)}, відвідано: {len(result.visited)}, "
          f"час: {result.elapsed * 1000:.2f} мс")
    if args.poster:
        render_poster(maze, result, algorithm=SOLVER_LABELS[args.solver],
                      filename=args.poster)
        print(f"Постер збережено: {args.poster}")
    if args.gif:
        print(f"GIF збережено: {animate_solve(maze, result, args.gif, scale=args.scale)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Точка входу: розбирає аргументи й виконує вибрану команду."""
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
