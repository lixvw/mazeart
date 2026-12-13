from __future__ import annotations
import numpy as np


def to_gray(img: np.ndarray) -> np.ndarray:
    """Перетворює зображення на градації сірого.

    Вхід: масив (H, W), (H, W, 3) або (H, W, 4), значення 0..255.
    Вихід: масив uint8 форми (H, W).
    """
    if img.ndim == 2:
        return img.astype(np.uint8)

    rgb = img[..., :3].astype(np.float64)
    coeffs = np.array([0.299, 0.587, 0.114])
    gray = rgb @ coeffs
    return np.clip(np.rint(gray), 0, 255).astype(np.uint8)


def resize_mean(img: np.ndarray, new_h: int, new_w: int) -> np.ndarray:
    """Змінює розмір зображення усередненням блоків (без готових resize).

    Кожен піксель результату це середнє значення своєї ділянки вхідного
    зображення. Працює для (H, W) і (H, W, 3). Повертає float64.
    Якщо вхід менший за вихід, ділянки по 1 пікселю (піксель повторюється).
    """
    if new_h < 1 or new_w < 1:
        raise ValueError("Новий розмір має бути не менше 1x1")

    h, w = img.shape[:2]
    data = img.astype(np.float64)
    out = np.empty((new_h, new_w) + data.shape[2:], dtype=np.float64)

    for i in range(new_h):
        r0 = i * h // new_h
        r1 = max(-(-(i + 1) * h // new_h), r0 + 1)
        for j in range(new_w):
            c0 = j * w // new_w
            c1 = max(-(-(j + 1) * w // new_w), c0 + 1)
            out[i, j] = data[r0:r1, c0:c1].mean(axis=(0, 1))
    return out
def pixelate(img: np.ndarray, block: int = 8) -> np.ndarray:
    """Піксель-арт: кожен квадрат block x block заливається середнім кольором.

    Вхід: (H, W) або (H, W, 3), uint8. Вихід: масив uint8 тієї самої форми.
    """
    if block < 1:
        raise ValueError("Розмір блоку має бути не менше 1")

    h, w = img.shape[:2]
    small_h = -(-h // block)
    small_w = -(-w // block)

    small = resize_mean(img, small_h, small_w)

    big = np.repeat(np.repeat(small, block, axis=0), block, axis=1)
    big = big[:h, :w]
    return np.clip(np.rint(big), 0, 255).astype(np.uint8)

def mosaic(
    img: np.ndarray,
    tile: int = 10,
    gap: int = 1,
    grout: int = 30,
) -> np.ndarray:
    """Мозаїка: плитки tile x tile одного кольору, між ними шви товщиною gap.

    grout: яскравість шва (0..255), для кольорової картинки однакова в усіх каналах.
    Вхід: (H, W) або (H, W, 3), uint8. Вихід: масив uint8 тієї самої форми.
    """
    if tile < 2:
        raise ValueError("Розмір плитки має бути не менше 2")
    if gap < 0 or gap >= tile:
        raise ValueError("Товщина шва має бути від 0 до tile-1")

    out = pixelate(img, block=tile)
    h, w = out.shape[:2]

    rows = np.arange(h) % tile
    cols = np.arange(w) % tile
    seam_rows = rows >= tile - gap
    seam_cols = cols >= tile - gap

    out[seam_rows, :] = grout
    out[:, seam_cols] = grout
    return out


def mosaic(
    img: np.ndarray,
    tile: int = 10,
    gap: int = 1,
    grout: int = 30,
) -> np.ndarray:
    """Мозаїка: плитки tile x tile одного кольору, між ними шви товщиною gap.

    grout: яскравість шва (0..255), для кольорової картинки однакова в усіх каналах.
    Вхід: (H, W) або (H, W, 3), uint8. Вихід: масив uint8 тієї самої форми.
    """
    if tile < 2:
        raise ValueError("Розмір плитки має бути не менше 2")
    if gap < 0 or gap >= tile:
        raise ValueError("Товщина шва має бути від 0 до tile-1")

    out = pixelate(img, block=tile)
    h, w = out.shape[:2]

    rows = np.arange(h) % tile
    cols = np.arange(w) % tile
    seam_rows = rows >= tile - gap
    seam_cols = cols >= tile - gap

    out[seam_rows, :] = grout
    out[:, seam_cols] = grout
    return out

ASCII_CHARS = " .:-=+*#%@"  # від «порожнього» символу до «густого»


def to_ascii(
    img: np.ndarray,
    cols: int = 80,
    chars: str = ASCII_CHARS,
    invert: bool = False,
) -> str:
    """ASCII-арт: повертає текст, де яскравість пікселя замінено символом.

    cols: ширина результату в символах.
    chars: шкала символів від найменш до найбільш «густого».
    invert: False: світле -> густі символи (для темного фону терміналу);
            True: навпаки (для білого паперу).
    """
    if cols < 1:
        raise ValueError("Ширина має бути не менше 1 символу")
    if len(chars) < 2:
        raise ValueError("Шкала має містити щонайменше 2 символи")

    gray = to_gray(img)
    h, w = gray.shape

    rows = max(1, round(cols * h / w * 0.5))
    small = resize_mean(gray, rows, cols)

    last = len(chars) - 1
    index = np.rint(small / 255.0 * last).astype(int)
    if invert:
        index = last - index

    lookup = np.array(list(chars))
    lines = ["".join(row) for row in lookup[index]]
    return "\n".join(lines)