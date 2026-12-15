"""GIF-анімація розв'язування лабіринту (Pillow + numpy)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from mazeart.maze import Maze, SolveResult
from mazeart.art.animate import _frame_indices
from mazeart.art.render import (
    array_to_image,
    _path_to_pixels,
    PATH_START_COLOR,
    PATH_END_COLOR,
)

VISITED_COLOR = (255, 214, 140)  # бурштиновий колір відвіданих клітинок


def _upscale(rgb: np.ndarray, scale: int) -> Image.Image:
    """Enlarge an RGB array ``scale`` times and wrap it in an image."""
    big = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)


def _path_colors(count: int, start, end) -> np.ndarray:
    """Return ``count`` RGB colours forming a gradient from ``start`` to ``end``."""
    t = np.linspace(0.0, 1.0, count)[:, None]
    return ((1 - t) * np.array(start) + t * np.array(end)).astype(np.uint8)


def animate_solve(
    maze: Maze,
    result: SolveResult,
    filename: str | Path,
    scale: int = 10,
    max_frames: int = 100,
    path_frames: int = 30,
    frame_ms: int = 50,
    last_frame_ms: int = 2000,
) -> Path:
    """Save a GIF of a solver run: visited cells fill in, then the path is drawn.

    Args:
        maze (Maze): A generated maze.
        result (SolveResult): Result with non-empty ``visited`` and ``path``.
        filename (str | pathlib.Path): Output path ending in ``.gif``.
        scale (int): Pixels per array element.
        max_frames (int): Maximum frames of the visiting phase.
        path_frames (int): Maximum frames of the path-drawing phase.
        frame_ms (int): Frame duration in milliseconds.
        last_frame_ms (int): Duration of the final frame in milliseconds.

    Returns:
        pathlib.Path: The path written.

    Raises:
        ValueError: If the extension is not ``.gif``, ``visited`` or ``path`` is
            empty, a cell is outside the maze, or a frame/scale parameter is
            smaller than 1.

    Examples:
        >>> import tempfile, pathlib
        >>> from mazeart.maze import Maze, generate_dfs, solve_bfs
        >>> from mazeart.art.solve_anim import animate_solve
        >>> maze = Maze(4, 4)
        >>> _ = generate_dfs(maze, seed=1)
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     animate_solve(maze, solve_bfs(maze), pathlib.Path(tmp) / "s.gif", scale=4).exists()
        True
    """
    out = Path(filename)
    if out.suffix.lower() != ".gif":
        raise ValueError("Файл має мати розширення .gif")
    visited = list(result.visited)
    route = list(result.path)
    if len(visited) == 0:
        raise ValueError("Список visited порожній, анімувати нічого")
    if len(route) == 0:
        raise ValueError("Шлях порожній, анімувати нічого")
    if max_frames < 1 or path_frames < 1:
        raise ValueError("max_frames і path_frames мають бути не менше 1")
    if scale < 1:
        raise ValueError("scale має бути не менше 1")
    for cell in visited + route:
        if not maze.in_bounds(cell):
            raise ValueError(f"Клітинка {cell} поза лабіринтом")

    rgb = np.array(array_to_image(maze.to_array(), scale=1))
    frames = [_upscale(rgb, scale)]                   # кадр 0: чистий лабіринт

    # Фаза 1: заливка відвіданих клітинок
    seen: set = set()
    keep = set(_frame_indices(len(visited), max_frames))
    for i, cell in enumerate(visited):
        r, c = cell
        rgb[2 * r + 1, 2 * c + 1] = VISITED_COLOR
        for n in maze.open_neighbors(cell):
            if n in seen:                             # міст до відвіданого сусіда
                rgb[r + n[0] + 1, c + n[1] + 1] = VISITED_COLOR
        seen.add(cell)
        if i in keep:
            frames.append(_upscale(rgb, scale))

    # Фаза 2: шлях градієнтом, порція за порцією
    pixels = _path_to_pixels(route)
    colors = _path_colors(len(pixels), PATH_START_COLOR, PATH_END_COLOR)
    done = 0
    for k in _frame_indices(len(pixels), path_frames):
        for j in range(done, k + 1):
            rgb[pixels[j]] = colors[j]
        done = k + 1
        frames.append(_upscale(rgb, scale))

    durations = [frame_ms] * (len(frames) - 1) + [last_frame_ms]
    out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=durations, loop=0)
    return out