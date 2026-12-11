"""Демо: як картинка проступає в лабіринті. Запуск: python scripts/demo_image_maze.py [шлях_до_фото]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from mazeart.maze import Maze, generate_dfs, generate_prim, generate_kruskal
from mazeart.art.image_maze import image_to_weights
from mazeart.art.render import array_to_image, save_png

OUT = Path("out")
SIZE = 80  # лабіринт 80x80 клітинок


def make_test_image(path: Path) -> None:
    """Тестова картинка: темне коло на світлому тлі."""
    yy, xx = np.mgrid[0:400, 0:400]
    dist = np.hypot(yy - 200, xx - 200)
    img = np.where(dist < 120, 30, 230).astype(np.uint8)
    OUT.mkdir(exist_ok=True)
    Image.fromarray(img).save(path)


def order_picture(steps, height, width, scale=6) -> Image.Image:
    """Сірий малюнок: чим пізніше клітинку «відкрили», тим вона світліша."""
    order = np.zeros((height, width))
    for i, (a, b) in enumerate(steps):
        order[b] = i
    gray = np.rint(255 * order / order.max()).astype(np.uint8)
    big = np.repeat(np.repeat(gray, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)


def main() -> None:
    if len(sys.argv) > 1:
        source = Path(sys.argv[1])
    else:
        source = OUT / "test_circle.png"
        make_test_image(source)

    generators = {"dfs": generate_dfs, "prim": generate_prim, "kruskal": generate_kruskal}
    for name, gen in generators.items():
        for invert in (False, True):
            maze = Maze(SIZE, SIZE)
            weights = image_to_weights(source, maze, invert=invert)
            steps = gen(maze, weights=weights, seed=1)

            order = np.zeros((SIZE, SIZE))
            for i, (a, b) in enumerate(steps):
                order[b] = i
            corr = np.corrcoef(order.ravel(), weights.ravel())[0, 1]

            tag = f"{name}_{'inv' if invert else 'normal'}"
            save_png(array_to_image(maze.to_array(), scale=8), OUT / f"{tag}_maze.png")
            save_png(order_picture(steps, SIZE, SIZE), OUT / f"{tag}_order.png")
            print(f"{tag}: кореляція вага/порядок = {corr:.3f}")


if __name__ == "__main__":
    main()