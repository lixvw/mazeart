"""Розфарбовування проходів лабіринту за номером кроку генерації."""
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
    """Малює лабіринт, де прохід має колір залежно від кроку, на якому його відкрили.

    steps: список (a, b), який повернув generate_xxx.
    Ранні кроки мають early_color, пізні late_color, стіни wall_color.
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