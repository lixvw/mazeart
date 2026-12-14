"""Демо: лабіринт, пофарбований за кроком генерації.
Запуск: python scripts/demo_color_order.py [шлях_до_фото]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from mazeart.art.image_maze import image_to_weights
from mazeart.art.order_color import color_by_order
from mazeart.art.render import save_png
from mazeart.maze import Maze, generate_kruskal, generate_prim

OUT = Path("out")
SIZE = 80


def ensure_test_image(path: Path) -> None:
    """Створює тестове коло, якщо файлу ще немає."""
    if path.exists():
        return
    yy, xx = np.mgrid[0:400, 0:400]
    dist = np.hypot(yy - 200, xx - 200)
    img = np.where(dist < 120, 30, 230).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img).save(path)


def main() -> None:
    if len(sys.argv) > 1:
        source = Path(sys.argv[1])
    else:
        source = OUT / "test_circle.png"
        ensure_test_image(source)

    generators = {"prim": generate_prim, "kruskal": generate_kruskal}
    for name, gen in generators.items():
        for invert in (False, True):
            maze = Maze(SIZE, SIZE)
            weights = image_to_weights(source, maze, invert=invert)
            steps = gen(maze, weights=weights, seed=1)
            tag = f"{name}_{'inv' if invert else 'normal'}"
            img = color_by_order(maze, steps, scale=8)
            save_png(img, OUT / f"{tag}_colored.png")
            print("збережено", tag)


if __name__ == "__main__":
    main()