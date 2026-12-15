"""Командний рядок MazeArt: mazeart generate / solve / image."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable

from mazeart.maze import (
    Maze,
    generate_dfs, generate_prim, generate_kruskal,
    solve_bfs, solve_astar, solve_dijkstra,
)
from mazeart.art.render import array_to_image, save_png, draw_path, render_poster
from mazeart.art.animate import animate_generation
from mazeart.art.solve_anim import animate_solve
from mazeart.art.tint import image_maze

GENERATORS = {"dfs": generate_dfs, "prim": generate_prim, "kruskal": generate_kruskal}
SOLVERS = {"bfs": solve_bfs, "astar": solve_astar, "dijkstra": solve_dijkstra}
SOLVER_LABELS = {"bfs": "BFS", "astar": "A*", "dijkstra": "Dijkstra"}


def _int_at_least(minimum: int) -> Callable[[str], int]:
    """Return an argparse type that accepts integers not smaller than ``minimum``."""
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
    """Add the options shared by the ``generate`` and ``solve`` commands."""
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
    """Build the argument parser of the ``mazeart`` command.

    Returns:
        argparse.ArgumentParser: Parser with the ``generate``, ``solve`` and
        ``image`` sub-commands.

    Examples:
        >>> from mazeart.cli import build_parser
        >>> args = build_parser().parse_args(["generate", "--width", "5"])
        >>> args.command, args.width
        ('generate', 5)
    """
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

    img = sub.add_parser("image", help="лабіринт, розфарбований за зображенням")
    img.add_argument("image", help="шлях до зображення")
    img.add_argument("--width", type=_int_at_least(2), default=80,
                     help="ширина лабіринту в клітинках (за замовчуванням 80)")
    img.add_argument("--height", type=_int_at_least(2), default=80,
                     help="висота лабіринту в клітинках (за замовчуванням 80)")
    img.add_argument("--algorithm", choices=sorted(GENERATORS), default="prim",
                     help="алгоритм генерації")
    img.add_argument("--seed", type=int, default=None,
                     help="число для відтворюваності результату")
    img.add_argument("--scale", type=_int_at_least(1), default=8,
                     help="розмір однієї точки в пікселях")
    img.add_argument("--invert", action="store_true",
                     help="інвертувати яскравість зображення")
    img.add_argument("--output", default="out/tinted.png", help="куди зберегти PNG")
    img.set_defaults(func=cmd_image)
    return parser


def _build_maze(args: argparse.Namespace):
    """Create a maze from CLI arguments and return it with the generator steps."""
    maze = Maze(args.width, args.height)
    steps = GENERATORS[args.algorithm](maze, seed=args.seed)
    return maze, steps


def cmd_generate(args: argparse.Namespace) -> int:
    """Run the ``generate`` command: save the maze PNG and optionally a GIF.

    Args:
        args (argparse.Namespace): Parsed arguments from :func:`build_parser`.

    Returns:
        int: Exit code, 0 on success.

    Examples:
        >>> import tempfile, os
        >>> from mazeart.cli import build_parser, cmd_generate
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     out = os.path.join(tmp, "m.png")
        ...     argv = ["generate", "--width", "5", "--height", "5", "--seed", "1", "--output", out]
        ...     cmd_generate(build_parser().parse_args(argv))  # doctest: +ELLIPSIS
        Лабіринт збережено: ...
        0
    """
    maze, steps = _build_maze(args)
    img = array_to_image(maze.to_array(), scale=args.scale)
    print(f"Лабіринт збережено: {save_png(img, args.output)}")
    if args.gif:
        print(f"GIF збережено: {animate_generation(maze, steps, args.gif, scale=args.scale)}")
    return 0


def cmd_solve(args: argparse.Namespace) -> int:
    """Run the ``solve`` command: generate, solve and save the solution image.

    Args:
        args (argparse.Namespace): Parsed arguments from :func:`build_parser`.

    Returns:
        int: Exit code, 0 on success.

    Examples:
        >>> import tempfile, os
        >>> from mazeart.cli import build_parser, cmd_solve
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     out = os.path.join(tmp, "s.png")
        ...     argv = ["solve", "--width", "5", "--height", "5", "--seed", "1", "--output", out]
        ...     cmd_solve(build_parser().parse_args(argv))  # doctest: +ELLIPSIS
        Розв'язок збережено: ...
        Довжина шляху: 13, відвідано: ..., час: ... мс
        0
    """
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


def cmd_image(args: argparse.Namespace) -> int:
    """Run the ``image`` command: build a maze tinted with a picture.

    Args:
        args (argparse.Namespace): Parsed arguments from :func:`build_parser`.

    Returns:
        int: Exit code, 0 on success.

    Examples:
        >>> import tempfile, os
        >>> from PIL import Image
        >>> from mazeart.cli import build_parser, cmd_image
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     src = os.path.join(tmp, "in.png")
        ...     Image.new("L", (16, 16), 100).save(src)
        ...     argv = ["image", src, "--width", "4", "--height", "4",
        ...             "--output", os.path.join(tmp, "o.png")]
        ...     cmd_image(build_parser().parse_args(argv))  # doctest: +ELLIPSIS
        Лабіринт із зображення збережено: ...
        0
    """
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    image_maze(args.image, args.width, args.height, algorithm=args.algorithm,
               seed=args.seed, invert=args.invert, scale=args.scale, out=args.output)
    print(f"Лабіринт із зображення збережено: {args.output}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, run the chosen command and report errors.

    Args:
        argv (list[str] | None): Arguments; ``sys.argv[1:]`` when None.

    Returns:
        int: Exit code: 0 on success, 1 if an ``OSError`` or ``ValueError`` occurred.

    Examples:
        >>> import tempfile, os
        >>> from mazeart.cli import main
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     out = os.path.join(tmp, "o.png")
        ...     main(["image", os.path.join(tmp, "missing.png"), "--output", out])
        1
    """
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError) as err:
        print(f"Помилка: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
