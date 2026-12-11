"""Демо фільтрів. Запуск: python scripts/demo_filters.py [шлях_до_фото]"""
import sys
from pathlib import Path

from PIL import Image

from mazeart.art.filters import mosaic, pixelate, to_ascii, to_gray
from mazeart.art.image_maze import load_image

OUT = Path("out")


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "test_circle.png"
    img = load_image(source)
    OUT.mkdir(exist_ok=True)

    Image.fromarray(to_gray(img)).save(OUT / "filter_gray.png")    
    block = max(4, img.shape[1] // 40)  # приблизно 40 плиток по ширині
    Image.fromarray(pixelate(img, block=block)).save(OUT / "filter_pixel.png")
    Image.fromarray(mosaic(img, tile=block, gap=max(1, block // 8))).save(OUT / "filter_mosaic.png")
    text = to_ascii(img, cols=60)
    (OUT / "filter_ascii.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()