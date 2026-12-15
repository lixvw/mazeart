"""Покрокові GIF-анімації лабіринтів (Pillow + numpy)."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image

from mazeart.maze import Maze
from mazeart.art.render import array_to_image, PATH_START_COLOR

Cell = tuple[int, int]   # (рядок, стовпець)
Step = tuple[Cell, Cell]  # (клітинка_a, клітинка_b): між ними прибрали стіну

HIGHLIGHT_COLOR = PATH_START_COLOR  # колір підсвітки останнього кроку


def _frame_indices(total: int, max_frames: int) -> list[int]:
    """Choose at most ``max_frames`` step indices to render, always including the last."""
    stride = math.ceil(total / max_frames)       # кожен stride-й крок
    indices = list(range(stride - 1, total, stride))
    if indices[-1] != total - 1:
        indices.append(total - 1)
    return indices


def _initial_grid(width: int, height: int) -> np.ndarray:
    """Return the starting pixel grid: all cells open, all walls present."""
    arr = np.ones((2 * height + 1, 2 * width + 1), dtype=np.uint8)
    arr[1::2, 1::2] = 0   # непарні рядки й стовпці це клітинки
    return arr


def _open_bridge(arr: np.ndarray, a: Cell, b: Cell) -> tuple[int, int]:
    """Open the wall pixel between adjacent cells ``a`` and ``b`` and return its position."""
    height = (arr.shape[0] - 1) // 2
    width = (arr.shape[1] - 1) // 2
    for r, c in (a, b):
        if not (0 <= r < height and 0 <= c < width):
            raise ValueError(f"Клітинка {(r, c)} поза лабіринтом")
    if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
        raise ValueError(f"Клітинки {a} і {b} не є сусідніми")
    pixel = (a[0] + b[0] + 1, a[1] + b[1] + 1)
    arr[pixel] = 0
    return pixel


def _render_frame(arr: np.ndarray, scale: int,
                  highlight: list[tuple[int, int]]) -> Image.Image:
    """Render one animation frame with the given pixels highlighted."""
    rgb = np.array(array_to_image(arr, scale=1))
    for r, c in highlight:
        rgb[r, c] = HIGHLIGHT_COLOR
    big = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)


def animate_generation(
    maze: Maze,
    steps: list[Step],
    filename: str | Path,
    scale: int = 10,
    max_frames: int = 120,
    frame_ms: int = 60,
    last_frame_ms: int = 1500,
) -> Path:
    """Save a GIF showing the maze being carved step by step.

    Args:
        maze (Maze): Maze whose size is used.
        steps (list[tuple[Cell, Cell]]): Steps returned by a ``generate_*`` function.
        filename (str | pathlib.Path): Output path ending in ``.gif``.
        scale (int): Pixels per array element.
        max_frames (int): Maximum number of frames (initial grid excluded).
        frame_ms (int): Frame duration in milliseconds.
        last_frame_ms (int): Duration of the final frame in milliseconds.

    Returns:
        pathlib.Path: The path written.

    Raises:
        ValueError: If the extension is not ``.gif``, ``steps`` is empty, or
            ``max_frames`` / ``scale`` is smaller than 1.

    Examples:
        >>> import tempfile, pathlib
        >>> from mazeart.maze import Maze, generate_dfs
        >>> from mazeart.art.animate import animate_generation
        >>> maze = Maze(4, 4)
        >>> steps = generate_dfs(maze, seed=1)
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     animate_generation(maze, steps, pathlib.Path(tmp) / "g.gif", scale=4).exists()
        True
    """
    path = Path(filename)
    if path.suffix.lower() != ".gif":
        raise ValueError("Файл має мати розширення .gif")
    if len(steps) == 0:
        raise ValueError("Список кроків порожній, анімувати нічого")
    if max_frames < 1:
        raise ValueError("max_frames має бути не менше 1")
    if scale < 1:
        raise ValueError("scale має бути не менше 1")

    arr = _initial_grid(maze.width, maze.height)
    keep = set(_frame_indices(len(steps), max_frames))
    last = len(steps) - 1

    frames = [_render_frame(arr, scale, [])]          # початкова сітка
    for i, (a, b) in enumerate(steps):
        bridge = _open_bridge(arr, a, b)
        if i in keep:
            if i == last:
                highlight = []                        # фінал без підсвітки
            else:
                highlight = [bridge, (2 * b[0] + 1, 2 * b[1] + 1)]
            frames.append(_render_frame(arr, scale, highlight))

    durations = [frame_ms] * (len(frames) - 1) + [last_frame_ms]
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
    )
    return path