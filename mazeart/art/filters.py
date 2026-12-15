"""Image filters implemented with numpy: grayscale, resize, pixel art, mosaic, ASCII."""
from __future__ import annotations
import numpy as np
from mazeart._validation import check_array, check_bool, check_int, check_rows, check_seed, check_sizes


def to_gray(img: np.ndarray) -> np.ndarray:
    """Convert an image to grayscale (ITU-R 601 luma weights).

    Args:
        img (numpy.ndarray): Array ``(H, W)``, ``(H, W, 3)`` or ``(H, W, 4)``
            with values 0..255. An alpha channel is ignored.

    Returns:
        numpy.ndarray: ``uint8`` array of shape ``(H, W)``.

    Raises:
        TypeError: If ``img`` is not a numeric numpy array.
        ValueError: If ``img`` is empty, not 2-D/3-D, or has fewer than 3 channels.

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.filters import to_gray
        >>> to_gray(np.array([[[255, 0, 0]]], dtype=np.uint8)).tolist()
        [[76]]
    """
    check_array(img, "img", ndim=(2, 3))
    if img.ndim == 3 and img.shape[2] < 3:
        raise ValueError(f"img must have at least 3 channels, got {img.shape[2]}")
    if img.ndim == 2:
        return img.astype(np.uint8)

    rgb = img[..., :3].astype(np.float64)
    coeffs = np.array([0.299, 0.587, 0.114])
    gray = rgb @ coeffs
    return np.clip(np.rint(gray), 0, 255).astype(np.uint8)


def resize_mean(img: np.ndarray, new_h: int, new_w: int) -> np.ndarray:
    """Resize an image by averaging blocks (no external resize routine).

    Each output pixel is the mean of its source region; if the input is
    smaller than the output, source pixels are repeated.

    Args:
        img (numpy.ndarray): Array ``(H, W)`` or ``(H, W, C)``.
        new_h (int): Output height, at least 1.
        new_w (int): Output width, at least 1.

    Returns:
        numpy.ndarray: ``float64`` array of shape ``(new_h, new_w[, C])``.

    Raises:
        ValueError: If ``new_h`` or ``new_w`` is smaller than 1.

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.filters import resize_mean
        >>> resize_mean(np.arange(16, dtype=float).reshape(4, 4), 2, 2).tolist()
        [[2.5, 4.5], [10.5, 12.5]]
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
    """Pixel-art effect: fill each ``block`` x ``block`` square with its mean colour.

    Args:
        img (numpy.ndarray): ``uint8`` array ``(H, W)`` or ``(H, W, 3)``.
        block (int): Square size in pixels, at least 1.

    Returns:
        numpy.ndarray: ``uint8`` array with the same shape as ``img``.

    Raises:
        ValueError: If ``block`` is smaller than 1.

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.filters import pixelate
        >>> pixelate(np.arange(16, dtype=np.uint8).reshape(4, 4), 2).tolist()
        [[2, 2, 4, 4], [2, 2, 4, 4], [10, 10, 12, 12], [10, 10, 12, 12]]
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
    """Mosaic effect: uniform tiles separated by grout lines.

    Args:
        img (numpy.ndarray): ``uint8`` array ``(H, W)`` or ``(H, W, 3)``.
        tile (int): Tile size in pixels, at least 2.
        gap (int): Grout thickness, from 0 to ``tile - 1``.
        grout (int): Grout brightness 0..255 (same in every channel).

    Returns:
        numpy.ndarray: ``uint8`` array with the same shape as ``img``.

    Raises:
        ValueError: If ``tile`` < 2 or ``gap`` is outside ``0 .. tile-1``.

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.filters import mosaic
        >>> mosaic(np.full((4, 4), 100, dtype=np.uint8), tile=2, gap=1, grout=30).tolist()
        [[100, 30, 100, 30], [30, 30, 30, 30], [100, 30, 100, 30], [30, 30, 30, 30]]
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
    """Convert an image to ASCII art.

    Args:
        img (numpy.ndarray): Image array accepted by :func:`to_gray`.
        cols (int): Output width in characters, at least 1.
        chars (str): Character ramp from "empty" to "dense", at least 2 characters.
        invert (bool): False maps bright pixels to dense characters (dark
            terminal); True does the opposite (white paper).

    Returns:
        str: Lines of text joined with newlines.

    Raises:
        ValueError: If ``cols`` < 1 or ``chars`` has fewer than 2 characters.

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.filters import to_ascii
        >>> gradient = np.tile(np.array([0, 85, 170, 255], dtype=np.uint8), (2, 1))
        >>> to_ascii(gradient, cols=4)
        ' -*@'
        >>> to_ascii(gradient, cols=4, invert=True)
        '@*- '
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