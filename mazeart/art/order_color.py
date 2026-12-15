"""Colour maze passages by the step at which they were carved."""
from __future__ import annotations

import numpy as np
from PIL import Image

from mazeart.maze import Maze

Color = tuple[int, int, int]

WALL = (25, 25, 40)         # колір стін
EARLY = (15, 20, 70)        # колір найранішого кроку
LATE = (255, 225, 130)      # колір найпізнішого кроку


def color_by_order(
    maze: Maze,
    steps: list,
    scale: int = 8,
    wall_color: Color = WALL,
    early_color: Color = EARLY,
    late_color: Color = LATE,
) -> Image.Image:
    """Draw a maze whose passages are coloured by generation order.

    Args:
        maze (Maze): A generated maze.
        steps (list[tuple[Cell, Cell]]): Steps returned by a ``generate_*`` function.
        scale (int): Pixels per array element.
        wall_color (tuple[int, int, int]): RGB colour of walls.
        early_color (tuple[int, int, int]): RGB colour of the first step.
        late_color (tuple[int, int, int]): RGB colour of the last step.

    Returns:
        PIL.Image.Image: The rendered image.

    Raises:
        ValueError: If ``steps`` is empty or ``scale`` is smaller than 1.

    Examples:
        >>> from mazeart.maze import Maze, generate_dfs
        >>> from mazeart.art.order_color import color_by_order
        >>> maze = Maze(4, 4)
        >>> steps = generate_dfs(maze, seed=1)
        >>> color_by_order(maze, steps, scale=2).size
        (18, 18)
    """
    if len(steps) == 0:
        raise ValueError("Список кроків порожній, фарбувати нічого")
    if scale < 1:
        raise ValueError("scale має бути не менше 1")

    arr = maze.to_array()
    n = len(steps)

    # номер кроку для кожного пікселя; -1 означає «ще не задано»
    order = np.full(arr.shape, -1.0)
    for i, (a, b) in enumerate(steps):
        bridge = (a[0] + b[0] + 1, a[1] + b[1] + 1)
        order[bridge] = i
        for cell in (a, b):
            pixel = (2 * cell[0] + 1, 2 * cell[1] + 1)
            if order[pixel] < 0:
                order[pixel] = i
    order[order < 0] = 0

    t = (order / max(n - 1, 1))[..., None]
    colors = (1 - t) * np.array(early_color) + t * np.array(late_color)
    rgb = np.where(arr[..., None] == 1, np.array(wall_color), colors)
    rgb = np.rint(rgb).astype(np.uint8)

    big = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)