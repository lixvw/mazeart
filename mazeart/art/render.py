"""Малювання лабіринтів у зображення (Pillow + numpy)."""
from __future__ import annotations

import numpy as np
from PIL import Image

# Кольори за замовчуванням у форматі (R, G, B), кожне число 0..255
WALL_COLOR = (25, 25, 40)        # темно-синя стіна
PASSAGE_COLOR = (245, 245, 235)  # світло-кремовий прохід


def array_to_image(
    arr: np.ndarray,
    scale: int = 10,
    wall_color: tuple[int, int, int] = WALL_COLOR,
    passage_color: tuple[int, int, int] = PASSAGE_COLOR,
) -> Image.Image:
    """Перетворює масив лабіринту (1 = стіна, 0 = прохід) на RGB-картинку.

    arr: двовимірний масив від maze.to_array().
    scale: у скільки разів збільшити кожну точку масиву.
    """
    if arr.ndim != 2:
        raise ValueError("Масив лабіринту має бути двовимірним")
    if scale < 1:
        raise ValueError("scale має бути не менше 1")

    height, width = arr.shape
    rgb = np.empty((height, width, 3), dtype=np.uint8)
    rgb[arr == 1] = wall_color
    rgb[arr == 0] = passage_color

    big = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)