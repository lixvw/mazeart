"""Turn a picture into per-cell weights that steer maze generators."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

from mazeart.maze import Maze
from .filters import resize_mean, to_gray
from mazeart._validation import check_array, check_bool, check_int, check_rows, check_seed, check_sizes


def load_image(path: str | Path) -> np.ndarray:
    """Read an image file as an RGB ``uint8`` array; transparency becomes white.

    Args:
        path (str | pathlib.Path): Image file.

    Returns:
        numpy.ndarray: Array of shape ``(H, W, 3)``.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is not a readable image.

    Examples:
        >>> import tempfile, pathlib
        >>> from PIL import Image
        >>> from mazeart.art.image_maze import load_image
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = pathlib.Path(tmp) / "a.png"
        ...     Image.new("RGB", (4, 3), (10, 20, 30)).save(p)
        ...     load_image(p).shape
        (3, 4, 3)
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
    """Center-crop an image to the aspect ratio ``width : height``.

    Args:
        img (numpy.ndarray): Array ``(H, W[, C])``.
        width (int): Target aspect numerator.
        height (int): Target aspect denominator.

    Returns:
        numpy.ndarray: Cropped view of ``img``.

    Raises:
        TypeError: If ``img`` is not an array or the sizes are not integers.
        ValueError: If ``img`` is empty or a size is below 1.

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.image_maze import crop_to_aspect
        >>> crop_to_aspect(np.zeros((4, 8)), 1, 1).shape
        (4, 4)
    """
    check_array(img, "img", ndim=(2, 3))
    check_int(width, "width", minimum=1)
    check_int(height, "height", minimum=1)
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
    """Linearly rescale values to 0..1 (minimum to 0, maximum to 1).

    Args:
        values (numpy.ndarray): Any numeric array.

    Returns:
        numpy.ndarray: ``float64`` array; all zeros if the input is constant.

    Raises:
        TypeError: If ``values`` is not a numeric numpy array.
        ValueError: If ``values`` is empty.

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.image_maze import stretch_contrast
        >>> stretch_contrast(np.array([2.0, 4.0, 6.0])).tolist()
        [0.0, 0.5, 1.0]
    """
    check_array(values, "values")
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
    """Convert an image into generator weights for a maze.

    Args:
        image (str | pathlib.Path | numpy.ndarray): File path or array
            ``(H, W)`` / ``(H, W, 3)`` / ``(H, W, 4)``.
        maze (Maze): Maze whose size defines the output shape.
        invert (bool): False gives dark areas small weights; True the opposite.
            Smaller weights make generators carve those cells earlier.

    Returns:
        numpy.ndarray: Array ``(maze.height, maze.width)`` with values in 0..1.

    Raises:
        TypeError: If ``maze``, ``image`` or ``invert`` has the wrong type.

    Examples:
        >>> import numpy as np
        >>> from mazeart.maze import Maze
        >>> from mazeart.art.image_maze import image_to_weights
        >>> img = np.array([[0, 255], [255, 0]], dtype=np.uint8)
        >>> image_to_weights(img, Maze(2, 2)).tolist()
        [[0.0, 1.0], [1.0, 0.0]]
    """
    if not isinstance(maze, Maze):
        raise TypeError(f"maze must be a Maze, got {type(maze).__name__}")
    check_bool(invert, "invert")
    if not isinstance(image, (str, Path, np.ndarray)):
        raise TypeError(f"image must be a path or an array, got {type(image).__name__}")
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