"""Демо фільтрів. Запуск: python scripts/demo_filters.py [шлях_до_фото]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from mazeart.art.filters import mosaic, pixelate, to_ascii, to_gray
from mazeart.art.image_maze import load_image

OUT = Path("out")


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

    img = load_image(source)
    OUT.mkdir(exist_ok=True)

    block = max(4, img.shape[1] // 40)  # приблизно 40 плиток по ширині
    Image.fromarray(to_gray(img)).save(OUT / "filter_gray.png")
    Image.fromarray(pixelate(img, block=block)).save(OUT / "filter_pixel.png")
    Image.fromarray(mosaic(img, tile=block, gap=max(1, block // 8))).save(
        OUT / "filter_mosaic.png"
    )

    text = to_ascii(img, cols=60)
    (OUT / "filter_ascii.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()