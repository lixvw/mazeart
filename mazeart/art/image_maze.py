"""Перетворення картинки на ваги для генераторів лабіринтів."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

from mazeart.maze import Maze
from .filters import resize_mean, to_gray


def load_image(path: str | Path) -> np.ndarray:
    """Читає файл і повертає масив uint8 форми (H, W, 3) у форматі RGB.

    Прозорі ділянки (PNG з альфа-каналом) стають білими.
    """
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Файл не знайдено: {path}")

    try:
        with Image.open(path) as im:
            rgba = np.array(im.convert("RGBA"), dtype=np.float64)
    except UnidentifiedImageError as err:
        raise ValueError(f"Не вдалося прочитати як зображення: {path}") from err

    alpha = rgba[..., 3:4] / 255.0
    rgb = rgba[..., :3] * alpha + 255.0 * (1.0 - alpha)
    return np.rint(rgb).astype(np.uint8)


def crop_to_aspect(img: np.ndarray, width: int, height: int) -> np.ndarray:
    """Обрізає зображення по центру до співвідношення сторін width:height."""
    h, w = img.shape[:2]
    if w * height > h * width:
        # картинка ширша, ніж потрібно: обрізаємо з боків
        new_w = max(1, round(h * width / height))
        left = (w - new_w) // 2
        return img[:, left:left + new_w]
    # картинка вища (або вже підходить): обрізаємо зверху і знизу
    new_h = max(1, round(w * height / width))
    top = (h - new_h) // 2
    return img[top:top + new_h, :]


def stretch_contrast(values: np.ndarray) -> np.ndarray:
    """Розтягує значення на діапазон 0..1: мінімум -> 0, максимум -> 1."""
    lo = values.min()
    hi = values.max()
    if hi - lo < 1e-9:
        return np.zeros(values.shape, dtype=np.float64)
    return (values - lo) / (hi - lo)


def image_to_weights(
    image: str | Path | np.ndarray,
    maze: Maze,
    invert: bool = False,
) -> np.ndarray:
    """Повертає масив weights форми (maze.height, maze.width), значення 0..1.

    image: шлях до файлу або готовий масив (H, W) / (H, W, 3) / (H, W, 4).
    invert: False: темні ділянки отримують малі ваги; True: навпаки.
    У генераторах менша вага означає, що стіну прибирають раніше.
    """
    if isinstance(image, (str, Path)):
        img = load_image(image)
    else:
        img = np.asarray(image)

    gray = to_gray(img)
    cropped = crop_to_aspect(gray, maze.width, maze.height)
    small = resize_mean(cropped, maze.height, maze.width)
    weights = stretch_contrast(small)
    if invert:
        weights = 1.0 - weights
    return weights