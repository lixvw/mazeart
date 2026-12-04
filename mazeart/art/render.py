"""Малювання лабіринтів у зображення (Pillow + numpy + matplotlib)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.figure import Figure
from PIL import Image

from mazeart.maze import Maze, SolveResult

Cell = tuple[int, int]  # (рядок, стовпець), як у mazeart.maze

# Кольори за замовчуванням у форматі (R, G, B), кожне число 0..255
WALL_COLOR = (25, 25, 40)         # темно-синя стіна
PASSAGE_COLOR = (245, 245, 235)   # світло-кремовий прохід
PATH_START_COLOR = (255, 90, 60)  # початок шляху: червоно-помаранчевий
PATH_END_COLOR = (60, 120, 255)   # кінець шляху: синій

POSTER_BG = "#faf7f0"    # теплий кремовий фон постера
POSTER_TEXT = "#1a1a2e"  # темно-синій колір тексту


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


def save_png(image: Image.Image, filename: str | Path) -> Path:
    """Зберігає картинку у PNG-файл і повертає шлях до нього.

    Якщо папки не існує, створює її.
    """
    path = Path(filename)
    if path.suffix.lower() != ".png":
        raise ValueError("Файл має мати розширення .png")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path


def _path_to_pixels(path: list[Cell]) -> list[tuple[int, int]]:
    """Перетворює шлях із клітинок на список пікселів масиву to_array().

    Клітинка (r, c) лежить у пікселі (2r+1, 2c+1). Між двома сусідніми
    клітинками є піксель-міст, інакше шлях мав би дірки.
    """
    pixels: list[tuple[int, int]] = []
    for i, (r, c) in enumerate(path):
        if i > 0:
            prev_r, prev_c = path[i - 1]
            if abs(r - prev_r) + abs(c - prev_c) != 1:
                raise ValueError(
                    f"Клітинки {path[i - 1]} і {(r, c)} не є сусідніми"
                )
            pixels.append((prev_r + r + 1, prev_c + c + 1))  # міст
        pixels.append((2 * r + 1, 2 * c + 1))                # сама клітинка
    return pixels


def draw_path(
    arr: np.ndarray,
    path: list[Cell],
    scale: int = 10,
    start_color: tuple[int, int, int] = PATH_START_COLOR,
    end_color: tuple[int, int, int] = PATH_END_COLOR,
    wall_color: tuple[int, int, int] = WALL_COLOR,
    passage_color: tuple[int, int, int] = PASSAGE_COLOR,
) -> Image.Image:
    """Малює лабіринт із шляхом, який плавно змінює колір від старту до фінішу.

    arr: масив від maze.to_array().
    path: список клітинок (рядок, стовпець), наприклад SolveResult.path.
    """
    if len(path) == 0:
        raise ValueError("Шлях порожній, малювати нічого")
    if scale < 1:
        raise ValueError("scale має бути не менше 1")

    # Малюємо лабіринт у масштабі 1:1 і беремо його як масив numpy
    rgb = np.array(
        array_to_image(arr, scale=1, wall_color=wall_color,
                       passage_color=passage_color)
    )

    pixels = _path_to_pixels(path)
    rows = np.array([p[0] for p in pixels])
    cols = np.array([p[1] for p in pixels])
    if (rows.min() < 0 or cols.min() < 0
            or rows.max() >= rgb.shape[0] or cols.max() >= rgb.shape[1]):
        raise ValueError("Шлях виходить за межі лабіринту")

    # t іде від 0 до 1 рівномірно вздовж шляху; колір = суміш start і end
    t = np.linspace(0.0, 1.0, len(pixels))[:, None]
    colors = (1 - t) * np.array(start_color) + t * np.array(end_color)
    rgb[rows, cols] = colors.astype(np.uint8)

    big = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)


def render_poster(
    maze: Maze,
    result: SolveResult | None = None,
    title: str = "MazeArt",
    algorithm: str | None = None,
    filename: str | Path | None = None,
    scale: int = 12,
    dpi: int = 150,
) -> Figure:
    """Малює постер: заголовок, лабіринт (зі шляхом, якщо він є) і статистику.

    maze: лабіринт, який треба намалювати.
    result: результат розв'язувача; якщо None, малюємо лише лабіринт.
    algorithm: назва алгоритму для підпису (наприклад "A*").
    filename: якщо вказано, постер зберігається у цей файл.
    """
    arr = maze.to_array()
    if result is not None and len(result.path) > 0:
        img = draw_path(arr, result.path, scale=scale)
    else:
        img = array_to_image(arr, scale=scale)

    # Figure створюємо напряму, без pyplot: не відкриваються вікна
    # і не накопичуються фігури в пам'яті
    fig = Figure(figsize=(8, 10), facecolor=POSTER_BG)
    ax = fig.add_axes([0.06, 0.20, 0.88, 0.68])
    ax.imshow(img)
    ax.axis("off")

    subtitle = f"Лабіринт {maze.width}×{maze.height}"
    if algorithm:
        subtitle += f" · {algorithm}"

    fig.text(0.5, 0.94, title, ha="center", va="center",
             fontsize=30, fontweight="bold", color=POSTER_TEXT)
    fig.text(0.5, 0.90, subtitle, ha="center", va="center",
             fontsize=14, color=POSTER_TEXT)

    if result is not None:
        stats = [
            f"Довжина шляху: {len(result.path)}",
            f"Відвідано клітинок: {len(result.visited)}",
            f"Кроків: {result.steps}",
            f"Час: {result.elapsed * 1000:.2f} мс",
        ]
        fig.text(0.5, 0.11, "\n".join(stats), ha="center", va="center",
                 fontsize=12, color=POSTER_TEXT, linespacing=1.6)

    if filename is not None:
        out = Path(filename)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=dpi, facecolor=fig.get_facecolor())

    return fig