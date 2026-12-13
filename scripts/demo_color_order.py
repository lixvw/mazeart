"""Демо: лабіринт, пофарбований за кроком генерації.
Запуск: python scripts/demo_color_order.py [шлях_до_фото]"""
import sys
from pathlib import Path

from mazeart.art.image_maze import image_to_weights
from mazeart.art.order_color import color_by_order
from mazeart.art.render import save_png
from mazeart.maze import Maze, generate_kruskal, generate_prim

OUT = Path("out")
SIZE = 80


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "test_circle.png"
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