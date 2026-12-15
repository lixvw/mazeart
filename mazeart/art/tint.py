"""Tint maze passages with the brightness of a source image."""
from __future__ import annotations
import argparse
import numpy as np
from PIL import Image

from mazeart.maze import Maze, generate_dfs, generate_prim, generate_kruskal
from mazeart.art.filters import resize_mean, to_gray
from mazeart.art.image_maze import crop_to_aspect, load_image, stretch_contrast
from mazeart._validation import check_array, check_bool, check_int, check_rows, check_seed, check_sizes

GENERATORS = {"dfs": generate_dfs, "prim": generate_prim, "kruskal": generate_kruskal}
WALL_COLOR = (28, 28, 42)


def load_gray(path, size) -> np.ndarray:
    """Load an image as a cropped, contrast-stretched grayscale array.

    The picture is center-cropped to the target proportions (no distortion).

    Args:
        path (str | pathlib.Path): Image file.
        size (tuple[int, int]): Output ``(rows, columns)``.

    Returns:
        numpy.ndarray: ``float64`` array of shape ``size`` with values in 0..1.

    Raises:
        TypeError: If ``size`` is not a pair of integers.
        ValueError: If a size component is below 1.

    Examples:
        >>> import tempfile, pathlib
        >>> from PIL import Image
        >>> from mazeart.art.tint import load_gray
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = pathlib.Path(tmp) / "a.png"
        ...     Image.new("L", (8, 8), 128).save(p)
        ...     load_gray(p, (4, 4)).shape
        (4, 4)
    """
    if not isinstance(size, (tuple, list)) or len(size) != 2:
        raise TypeError("size must be a (rows, columns) pair")
    check_int(size[0], "size[0]", minimum=1)
    check_int(size[1], "size[1]", minimum=1)
    gray = to_gray(load_image(path))
    gray = crop_to_aspect(gray, size[1], size[0])
    small = resize_mean(gray, size[0], size[1])
    return stretch_contrast(small / 255.0)


def tint_array(maze_arr: np.ndarray, gray: np.ndarray,
               invert: bool = False, min_light: float = 0.30) -> np.ndarray:
    """Colour a maze pixel array: dark uniform walls, passages shaded by ``gray``.

    Args:
        maze_arr (numpy.ndarray): ``(H, W)`` array, 1 wall and 0 passage.
        gray (numpy.ndarray): ``(H, W)`` brightness in 0..1.
        invert (bool): Invert the brightness.
        min_light (float): Minimum passage brightness so passages stay visible.

    Returns:
        numpy.ndarray: ``uint8`` RGB array of shape ``(H, W, 3)``.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If shapes differ or ``min_light`` is outside [0, 1].

    Examples:
        >>> import numpy as np
        >>> from mazeart.art.tint import tint_array
        >>> tint_array(np.array([[1, 0]]), np.array([[0.0, 1.0]])).tolist()
        [[[28, 28, 42], [255, 255, 255]]]
    """
    check_array(maze_arr, "maze_arr", ndim=(2,))
    check_array(gray, "gray", ndim=(2,))
    if gray.shape != maze_arr.shape:
        raise ValueError(f"gray must have shape {maze_arr.shape}, got {gray.shape}")
    check_bool(invert, "invert")
    if isinstance(min_light, bool) or not isinstance(min_light, (int, float)):
        raise TypeError("min_light must be a number")
    if not 0.0 <= min_light <= 1.0:
        raise ValueError(f"min_light must be in [0, 1], got {min_light}")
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
    """Generate a maze and tint it with an image.

    Args:
        image_path (str | pathlib.Path): Source image.
        width (int): Maze width in cells.
        height (int): Maze height in cells.
        algorithm (str): ``"dfs"``, ``"prim"`` or ``"kruskal"``.
        seed (int): Seed for reproducible output.
        invert (bool): Invert the image brightness.
        scale (int): Pixels per array element.
        use_weights (bool): Steer the generator with the image brightness.
        out (str | pathlib.Path | None): If given, the image is also saved there.

    Returns:
        PIL.Image.Image: The tinted maze image.

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If ``algorithm`` is unknown or a size is below 1.

    Examples:
        >>> import tempfile, pathlib
        >>> from PIL import Image
        >>> from mazeart.art.tint import image_maze
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     p = pathlib.Path(tmp) / "a.png"
        ...     Image.new("L", (16, 16), 100).save(p)
        ...     image_maze(p, width=4, height=4, scale=2).size
        (18, 18)
    """
    if algorithm not in GENERATORS:
        raise ValueError(f"unknown algorithm {algorithm!r}; choose from {sorted(GENERATORS)}")
    check_seed(seed)
    check_bool(invert, "invert")
    check_bool(use_weights, "use_weights")
    check_int(scale, "scale", minimum=1)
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
    """Command-line entry point of the tint module (``python -m mazeart.art.tint``).

    Examples:
        >>> main()  # doctest: +SKIP
    """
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
