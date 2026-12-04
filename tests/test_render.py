"""Тести модуля mazeart.art.render."""
import numpy as np
import pytest
from matplotlib.figure import Figure
from PIL import Image

from mazeart.maze import Maze, generate_dfs, solve_bfs
from mazeart.art.render import (
    array_to_image,
    save_png,
    draw_path,
    render_poster,
    WALL_COLOR,
    PASSAGE_COLOR,
    PATH_START_COLOR,
    PATH_END_COLOR,
)


# ---------- array_to_image ----------

def test_array_to_image_returns_pil_image():
    arr = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    img = array_to_image(arr)
    assert isinstance(img, Image.Image)


def test_array_to_image_size_is_scaled():
    arr = np.ones((7, 9), dtype=np.uint8)   # 7 рядків, 9 стовпців
    img = array_to_image(arr, scale=5)
    # У Pillow size = (ширина, висота) = (9*5, 7*5)
    assert img.size == (45, 35)


def test_array_to_image_colors():
    arr = np.array([[1, 0]], dtype=np.uint8)   # стіна, прохід
    img = array_to_image(arr, scale=3)
    assert img.getpixel((0, 0)) == WALL_COLOR       # перша точка: стіна
    assert img.getpixel((3, 0)) == PASSAGE_COLOR    # x=3 уже друга точка: прохід


def test_array_to_image_rejects_bad_scale():
    arr = np.ones((3, 3), dtype=np.uint8)
    with pytest.raises(ValueError):
        array_to_image(arr, scale=0)


def test_array_to_image_rejects_non_2d():
    with pytest.raises(ValueError):
        array_to_image(np.ones((3, 3, 3), dtype=np.uint8))


def test_array_to_image_with_real_maze():
    maze = Maze(6, 4)                      # ширина 6, висота 4
    generate_dfs(maze, seed=1)
    img = array_to_image(maze.to_array(), scale=4)
    assert img.size == ((2 * 6 + 1) * 4, (2 * 4 + 1) * 4)


# ---------- save_png ----------

def test_save_png_creates_file(tmp_path):
    img = array_to_image(np.ones((3, 3), dtype=np.uint8))
    result = save_png(img, tmp_path / "maze.png")
    assert result.exists()
    assert Image.open(result).size == img.size


def test_save_png_creates_missing_folder(tmp_path):
    img = array_to_image(np.ones((3, 3), dtype=np.uint8))
    result = save_png(img, tmp_path / "a" / "b" / "maze.png")
    assert result.exists()


def test_save_png_rejects_wrong_extension(tmp_path):
    img = array_to_image(np.ones((3, 3), dtype=np.uint8))
    with pytest.raises(ValueError):
        save_png(img, tmp_path / "maze.jpg")


# ---------- draw_path ----------

def _solved_maze(width=8, height=6):
    maze = Maze(width, height)
    generate_dfs(maze, seed=1)
    return maze, solve_bfs(maze).path


def test_draw_path_same_size_as_plain_image():
    maze, path = _solved_maze()
    arr = maze.to_array()
    assert draw_path(arr, path, scale=4).size == array_to_image(arr, scale=4).size


def test_draw_path_endpoints_have_gradient_colors():
    maze, path = _solved_maze(width=8, height=6)
    img = draw_path(maze.to_array(), path, scale=1)
    # старт (0,0) -> піксель рядок 1, стовпець 1 -> getpixel((x=1, y=1))
    assert img.getpixel((1, 1)) == PATH_START_COLOR
    # фініш (h-1, w-1) -> піксель рядок 2h-1, стовпець 2w-1
    assert img.getpixel((2 * 8 - 1, 2 * 6 - 1)) == PATH_END_COLOR


def test_draw_path_keeps_walls():
    maze, path = _solved_maze()
    img = draw_path(maze.to_array(), path, scale=1)
    assert img.getpixel((0, 0)) == WALL_COLOR   # кут завжди стіна


def test_draw_path_middle_differs_from_ends():
    maze, path = _solved_maze()
    img = draw_path(maze.to_array(), path, scale=1)
    mid_r, mid_c = path[len(path) // 2]
    mid = img.getpixel((2 * mid_c + 1, 2 * mid_r + 1))
    assert mid != PATH_START_COLOR and mid != PATH_END_COLOR


def test_draw_path_rejects_empty_path():
    with pytest.raises(ValueError):
        draw_path(np.zeros((3, 3), dtype=np.uint8), [])


def test_draw_path_rejects_non_adjacent_cells():
    maze, _ = _solved_maze()
    with pytest.raises(ValueError):
        draw_path(maze.to_array(), [(0, 0), (2, 2)])


def test_draw_path_rejects_out_of_bounds():
    with pytest.raises(ValueError):
        draw_path(np.ones((3, 3), dtype=np.uint8), [(5, 5)])


# ---------- render_poster ----------

def _all_text(fig):
    """Склеює весь текст, який є на постері, в один рядок."""
    return "\n".join(t.get_text() for t in fig.texts)


def test_render_poster_returns_figure():
    maze, _ = _solved_maze()
    fig = render_poster(maze, solve_bfs(maze))
    assert isinstance(fig, Figure)


def test_render_poster_saves_file_with_expected_size(tmp_path):
    maze, _ = _solved_maze()
    out = tmp_path / "posters" / "poster.png"
    render_poster(maze, solve_bfs(maze), filename=out, dpi=50)
    assert out.exists()
    # Полотно 8x10 дюймів при 50 dpi дає 400x500 пікселів
    assert Image.open(out).size == (400, 500)


def test_render_poster_works_without_result():
    maze, _ = _solved_maze()
    fig = render_poster(maze)
    assert "Довжина шляху" not in _all_text(fig)


def test_render_poster_contains_title_and_size():
    maze, _ = _solved_maze(width=8, height=6)
    fig = render_poster(maze, title="Мій лабіринт")
    text = _all_text(fig)
    assert "Мій лабіринт" in text
    assert "8×6" in text


def test_render_poster_contains_stats():
    maze, _ = _solved_maze()
    result = solve_bfs(maze)
    text = _all_text(render_poster(maze, result))
    assert f"Довжина шляху: {len(result.path)}" in text
    assert f"Кроків: {result.steps}" in text


def test_render_poster_rejects_bad_scale():
    maze, _ = _solved_maze()
    with pytest.raises(ValueError):
        render_poster(maze, scale=0)