"""Розфарбовування лабіринту за яскравістю зображення."""
from __future__ import annotations
import argparse
import numpy as np
from PIL import Image

from mazeart.maze import Maze, generate_dfs, generate_prim, generate_kruskal
from mazeart.art.filters import resize_mean, to_gray
from mazeart.art.image_maze import crop_to_aspect, load_image, stretch_contrast

GENERATORS = {"dfs": generate_dfs, "prim": generate_prim, "kruskal": generate_kruskal}
WALL_COLOR = (28, 28, 42)


def load_gray(path, size) -> np.ndarray:
    """Зображення -> масив float 0..1 розміру size=(рядків, стовпців).
    Зображення обрізається по центру до пропорцій size, щоб не розтягуватись.
    Контраст розтягується на весь діапазон, щоб форма добре проступала.
    Сірий і зменшення зроблені власними функціями на numpy (filters.py)."""
    gray = to_gray(load_image(path))
    gray = crop_to_aspect(gray, size[1], size[0])
    small = resize_mean(gray, size[0], size[1])
    return stretch_contrast(small / 255.0)


def tint_array(maze_arr: np.ndarray, gray: np.ndarray,
               invert: bool = False, min_light: float = 0.30) -> np.ndarray:
    """maze_arr: (H, W), 1 = стіна, 0 = прохід; gray: (H, W), 0..1.
    Стіни темні й однакові, а прохід фарбується відтінком сірого з картинки."""
    if invert:
        gray = 1.0 - gray
    light = min_light + (1.0 - min_light) * gray
    rgb = np.empty(maze_arr.shape + (3,), dtype=np.uint8)
    rgb[:] = WALL_COLOR
    passage = maze_arr == 0
    rgb[passage] = (255 * light[passage])[:, None].astype(np.uint8)
    return rgb


def image_maze(image_path, width: int = 80, height: int = 80,
               algorithm: str = "prim", seed: int = 1,
               invert: bool = False, scale: int = 8,
               use_weights: bool = True, out=None) -> Image.Image:
    """Створює лабіринт і розфарбовує його за зображенням."""
    maze = Maze(width, height)
    weights = load_gray(image_path, (height, width)) if use_weights else None
    GENERATORS[algorithm](maze, weights=weights, seed=seed)

    arr = maze.to_array()
    gray = load_gray(image_path, arr.shape)
    rgb = tint_array(arr, gray, invert=invert)
    img = Image.fromarray(rgb).resize(
        (arr.shape[1] * scale, arr.shape[0] * scale), Image.NEAREST)
    if out:
        img.save(out)
    return img


def main() -> None:
    p = argparse.ArgumentParser(description="Лабіринт, розфарбований за зображенням")
    p.add_argument("image")
    p.add_argument("--out", default="out/tinted.png")
    p.add_argument("--size", type=int, default=80)
    p.add_argument("--algo", choices=list(GENERATORS), default="prim")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--invert", action="store_true")
    a = p.parse_args()
    image_maze(a.image, a.size, a.size, a.algo, a.seed, a.invert, out=a.out)
    print("Збережено:", a.out)


if __name__ == "__main__":
    main()
