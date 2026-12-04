"""Тести модуля mazeart.art.solve_anim."""
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image

from mazeart.maze import Maze, generate_dfs, solve_bfs
from mazeart.art.render import PATH_START_COLOR, PATH_END_COLOR
from mazeart.art.solve_anim import animate_solve


def _solved(width=8, height=6):
    maze = Maze(width, height)
    generate_dfs(maze, seed=1)
    return maze, solve_bfs(maze)


def _close(color, expected, tol=25):
    """GIF стискає кольори до палітри, тому порівнюємо з допуском."""
    return max(abs(int(a) - int(b)) for a, b in zip(color, expected)) <= tol


def test_animate_solve_creates_gif_with_all_frames(tmp_path):
    maze, result = _solved()
    out = tmp_path / "gifs" / "solve.gif"
    animate_solve(maze, result, out, scale=3, max_frames=1000, path_frames=1000)
    assert out.exists()
    expected = 1 + len(result.visited) + (2 * len(result.path) - 1)
    with Image.open(out) as gif:
        assert gif.n_frames == expected
        assert gif.size == ((2 * 8 + 1) * 3, (2 * 6 + 1) * 3)


def test_animate_solve_respects_frame_limits(tmp_path):
    maze, result = _solved(width=12, height=12)
    out = tmp_path / "solve.gif"
    animate_solve(maze, result, out, scale=2, max_frames=10, path_frames=5)
    with Image.open(out) as gif:
        assert 3 <= gif.n_frames <= 1 + 10 + 5


def test_animate_solve_last_frame_shows_gradient_path(tmp_path):
    maze, result = _solved(width=8, height=6)
    out = tmp_path / "solve.gif"
    animate_solve(maze, result, out, scale=1, max_frames=20, path_frames=10)
    with Image.open(out) as gif:
        gif.seek(gif.n_frames - 1)
        last = gif.convert("RGB")
    assert _close(last.getpixel((1, 1)), PATH_START_COLOR)
    assert _close(last.getpixel((2 * 8 - 1, 2 * 6 - 1)), PATH_END_COLOR)


def test_animate_solve_rejects_wrong_extension(tmp_path):
    maze, result = _solved()
    with pytest.raises(ValueError):
        animate_solve(maze, result, tmp_path / "solve.png")


def test_animate_solve_rejects_empty_visited(tmp_path):
    maze, result = _solved()
    bad = SimpleNamespace(visited=[], path=result.path)
    with pytest.raises(ValueError):
        animate_solve(maze, bad, tmp_path / "solve.gif")


def test_animate_solve_rejects_empty_path(tmp_path):
    maze, result = _solved()
    bad = SimpleNamespace(visited=result.visited, path=[])
    with pytest.raises(ValueError):
        animate_solve(maze, bad, tmp_path / "solve.gif")


def test_animate_solve_rejects_bad_limits(tmp_path):
    maze, result = _solved()
    with pytest.raises(ValueError):
        animate_solve(maze, result, tmp_path / "a.gif", max_frames=0)
    with pytest.raises(ValueError):
        animate_solve(maze, result, tmp_path / "b.gif", path_frames=0)


def test_animate_solve_rejects_cell_outside_maze(tmp_path):
    maze, result = _solved()
    bad = SimpleNamespace(visited=[(99, 99)], path=result.path)
    with pytest.raises(ValueError):
        animate_solve(maze, bad, tmp_path / "solve.gif")