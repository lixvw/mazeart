"""Render mazes into images (Pillow, numpy and matplotlib)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.figure import Figure
from PIL import Image

from mazeart.maze import Maze, SolveResult
from mazeart._validation import check_array, check_bool, check_int, check_rows, check_seed, check_sizes

Cell = tuple[int, int]  # (рядок, стовпець), як у mazeart.maze

# Кольори за замовчуванням у форматі (R, G, B), кожне число 0..255
WALL_COLOR = (25, 25, 40)         # темно-синя стіна
PASSAGE_COLOR = (245, 245, 235)   # світло-кремовий прохід
PATH_START_COLOR = (255, 90, 60)  # початок шляху: червоно-помаранчевий
PATH_END_COLOR = (60, 120, 255)   # кінець шляху: синій

POSTER_BG = "#faf7f0"    # теплий кремовий фон постера
POSTER_TEXT = "#1a1a2e"  # темно-синій колір тексту


def array_to_image(
    arr: np.ndarray,
    scale: int = 10,
    wall_color: tuple[int, int, int] = WALL_COLOR,
    passage_color: tuple[int, int, int] = PASSAGE_COLOR,
) -> Image.Image:
    """Convert a maze pixel array into an RGB image.

    Args:
        arr (numpy.ndarray): 2-D array from :meth:`Maze.to_array` (1 wall, 0 passage).
        scale (int): Pixels per array element.
        wall_color (tuple[int, int, int]): RGB colour of walls.
        passage_color (tuple[int, int, int]): RGB colour of passages.

    Returns:
        PIL.Image.Image: The rendered image.

    Raises:
        ValueError: If ``arr`` is not 2-D or ``scale`` is smaller than 1.

    Examples:
        >>> from mazeart.maze import Maze
        >>> from mazeart.art.render import array_to_image
        >>> array_to_image(Maze(2, 2).to_array(), scale=3).size
        (15, 15)
    """
    if arr.ndim != 2:
        raise ValueError("Масив лабіринту має бути двовимірним")
    if scale < 1:
        raise ValueError("scale має бути не менше 1")

    height, width = arr.shape
    rgb = np.empty((height, width, 3), dtype=np.uint8)
    rgb[arr == 1] = wall_color
    rgb[arr == 0] = passage_color

    big = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)


def save_png(image: Image.Image, filename: str | Path) -> Path:
    """Save an image as PNG, creating parent folders if needed.

    Args:
        image (PIL.Image.Image): Image to save.
        filename (str | pathlib.Path): Destination ending in ``.png``.

    Returns:
        pathlib.Path: The path written.

    Raises:
        ValueError: If the file extension is not ``.png``.

    Examples:
        >>> import tempfile, pathlib
        >>> from PIL import Image
        >>> from mazeart.art.render import save_png
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     save_png(Image.new("RGB", (2, 2)), pathlib.Path(tmp) / "a" / "x.png").exists()
        True
    """
    path = Path(filename)
    if path.suffix.lower() != ".png":
        raise ValueError("Файл має мати розширення .png")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path


def _path_to_pixels(path: list[Cell]) -> list[tuple[int, int]]:
    """Expand a cell path into array pixels, including the bridge pixels between cells."""
    pixels: list[tuple[int, int]] = []
    for i, (r, c) in enumerate(path):
        if i > 0:
            prev_r, prev_c = path[i - 1]
            if abs(r - prev_r) + abs(c - prev_c) != 1:
                raise ValueError(
                    f"Клітинки {path[i - 1]} і {(r, c)} не є сусідніми"
                )
            pixels.append((prev_r + r + 1, prev_c + c + 1))  # міст
        pixels.append((2 * r + 1, 2 * c + 1))                # сама клітинка
    return pixels


def draw_path(
    arr: np.ndarray,
    path: list[Cell],
    scale: int = 10,
    start_color: tuple[int, int, int] = PATH_START_COLOR,
    end_color: tuple[int, int, int] = PATH_END_COLOR,
    wall_color: tuple[int, int, int] = WALL_COLOR,
    passage_color: tuple[int, int, int] = PASSAGE_COLOR,
) -> Image.Image:
    """Draw a maze with its solution path as a start-to-end colour gradient.

    Args:
        arr (numpy.ndarray): Array from :meth:`Maze.to_array`.
        path (list[tuple[int, int]]): Cells, e.g. ``SolveResult.path``.
        scale (int): Pixels per array element.
        start_color (tuple[int, int, int]): RGB colour at the path start.
        end_color (tuple[int, int, int]): RGB colour at the path end.
        wall_color (tuple[int, int, int]): RGB colour of walls.
        passage_color (tuple[int, int, int]): RGB colour of passages.

    Returns:
        PIL.Image.Image: The rendered image.

    Raises:
        ValueError: If the path is empty, not contiguous, leaves the maze, or
            ``scale`` is smaller than 1.

    Examples:
        >>> from mazeart.maze import Maze, generate_dfs, solve_bfs
        >>> from mazeart.art.render import draw_path
        >>> maze = Maze(3, 3)
        >>> _ = generate_dfs(maze, seed=1)
        >>> draw_path(maze.to_array(), solve_bfs(maze).path, scale=2).size
        (14, 14)
    """
    if len(path) == 0:
        raise ValueError("Шлях порожній, малювати нічого")
    if scale < 1:
        raise ValueError("scale має бути не менше 1")

    # Малюємо лабіринт у масштабі 1:1 і беремо його як масив numpy
    rgb = np.array(
        array_to_image(arr, scale=1, wall_color=wall_color,
                       passage_color=passage_color)
    )

    pixels = _path_to_pixels(path)
    rows = np.array([p[0] for p in pixels])
    cols = np.array([p[1] for p in pixels])
    if (rows.min() < 0 or cols.min() < 0
            or rows.max() >= rgb.shape[0] or cols.max() >= rgb.shape[1]):
        raise ValueError("Шлях виходить за межі лабіринту")

    # t іде від 0 до 1 рівномірно вздовж шляху; колір = суміш start і end
    t = np.linspace(0.0, 1.0, len(pixels))[:, None]
    colors = (1 - t) * np.array(start_color) + t * np.array(end_color)
    rgb[rows, cols] = colors.astype(np.uint8)

    big = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
    return Image.fromarray(big)


def render_poster(
    maze: Maze,
    result: SolveResult | None = None,
    title: str = "MazeArt",
    algorithm: str | None = None,
    filename: str | Path | None = None,
    scale: int = 12,
    dpi: int = 150,
) -> Figure:
    """Render a poster with title, maze (and solution) and statistics.

    Args:
        maze (Maze): Maze to draw.
        result (SolveResult | None): Solver result; if None only the maze is drawn.
        title (str): Poster title.
        algorithm (str | None): Algorithm label shown in the subtitle.
        filename (str | pathlib.Path | None): If given, the figure is saved there.
        scale (int): Pixels per maze array element.
        dpi (int): Resolution used when saving.

    Returns:
        matplotlib.figure.Figure: The poster figure (no pyplot window is opened).

    Raises:
        TypeError: If an argument has the wrong type.
        ValueError: If ``scale`` or ``dpi`` is below 1.

    Examples:
        >>> from mazeart.maze import Maze, generate_dfs, solve_astar
        >>> from mazeart.art.render import render_poster
        >>> maze = Maze(5, 5)
        >>> _ = generate_dfs(maze, seed=1)
        >>> fig = render_poster(maze, solve_astar(maze), algorithm="A*")
        >>> fig.get_size_inches().tolist()
        [8.0, 10.0]
    """
    if not isinstance(maze, Maze):
        raise TypeError(f"maze must be a Maze, got {type(maze).__name__}")
    if result is not None and not isinstance(result, SolveResult):
        raise TypeError(f"result must be a SolveResult or None, got {type(result).__name__}")
    if not isinstance(title, str):
        raise TypeError(f"title must be a string, got {type(title).__name__}")
    if algorithm is not None and not isinstance(algorithm, str):
        raise TypeError(f"algorithm must be a string or None, got {type(algorithm).__name__}")
    check_int(scale, "scale", minimum=1)
    check_int(dpi, "dpi", minimum=1)
    arr = maze.to_array()
    if result is not None and len(result.path) > 0:
        img = draw_path(arr, result.path, scale=scale)
    else:
        img = array_to_image(arr, scale=scale)

    # Figure створюємо напряму, без pyplot: не відкриваються вікна
    # і не накопичуються фігури в пам'яті
    fig = Figure(figsize=(8, 10), facecolor=POSTER_BG)
    ax = fig.add_axes([0.06, 0.20, 0.88, 0.68])
    ax.imshow(img)
    ax.axis("off")

    subtitle = f"Лабіринт {maze.width}×{maze.height}"
    if algorithm:
        subtitle += f" · {algorithm}"

    fig.text(0.5, 0.94, title, ha="center", va="center",
             fontsize=30, fontweight="bold", color=POSTER_TEXT)
    fig.text(0.5, 0.90, subtitle, ha="center", va="center",
             fontsize=14, color=POSTER_TEXT)

    if result is not None:
        stats = [
            f"Довжина шляху: {len(result.path)}",
            f"Відвідано клітинок: {len(result.visited)}",
            f"Кроків: {result.steps}",
            f"Час: {result.elapsed * 1000:.2f} мс",
        ]
        fig.text(0.5, 0.11, "\n".join(stats), ha="center", va="center",
                 fontsize=12, color=POSTER_TEXT, linespacing=1.6)

    if filename is not None:
        out = Path(filename)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=dpi, facecolor=fig.get_facecolor())

    return fig