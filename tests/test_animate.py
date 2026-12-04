"""Тести модуля mazeart.art.animate."""
import numpy as np
import pytest
from PIL import Image

from mazeart.maze import Maze, generate_dfs, generate_prim, generate_kruskal
from mazeart.art.render import array_to_image
from mazeart.art.animate import (
    animate_generation,
    _frame_indices,
    _initial_grid,
    _open_bridge,
)


def _generated(width=6, height=4, generator=generate_dfs):
    maze = Maze(width, height)
    steps = generator(maze, seed=1)
    return maze, steps


# ---------- _frame_indices ----------

def test_frame_indices_picks_every_nth_step():
    # 10 кроків, максимум 4 кадри: кожен 3-й крок + останній
    assert _frame_indices(10, 4) == [2, 5, 8, 9]


def test_frame_indices_keeps_all_when_few_steps():
    assert _frame_indices(5, 100) == [0, 1, 2, 3, 4]


def test_frame_indices_limit_and_last_step():
    for total in (1, 7, 100, 599, 600):
        idx = _frame_indices(total, 50)
        assert len(idx) <= 50
        assert idx[-1] == total - 1


# ---------- кроки генераторів відтворюють лабіринт ----------

@pytest.mark.parametrize("generator", [generate_dfs, generate_prim, generate_kruskal])
def test_steps_rebuild_the_maze(generator):
    maze, steps = _generated(generator=generator)
    arr = _initial_grid(maze.width, maze.height)
    for a, b in steps:
        _open_bridge(arr, a, b)
    assert np.array_equal(arr, maze.to_array())


# ---------- animate_generation ----------

def test_animate_generation_creates_gif_with_all_frames(tmp_path):
    maze, steps = _generated()
    out = tmp_path / "gifs" / "gen.gif"
    animate_generation(maze, steps, out, scale=3, max_frames=1000)
    assert out.exists()
    with Image.open(out) as gif:
        assert gif.n_frames == len(steps) + 1        # +1 це початкова сітка
        assert gif.size == ((2 * 6 + 1) * 3, (2 * 4 + 1) * 3)


def test_animate_generation_respects_max_frames(tmp_path):
    maze, steps = _generated(width=10, height=10)
    out = tmp_path / "gen.gif"
    animate_generation(maze, steps, out, scale=2, max_frames=10)
    with Image.open(out) as gif:
        assert 2 <= gif.n_frames <= 11               # 10 кадрів + сітка


def test_animate_generation_last_frame_is_finished_maze(tmp_path):
    maze, steps = _generated()
    out = tmp_path / "gen.gif"
    animate_generation(maze, steps, out, scale=3, max_frames=20)
    with Image.open(out) as gif:
        gif.seek(gif.n_frames - 1)
        last = gif.convert("RGB")
    expected = array_to_image(maze.to_array(), scale=3)
    assert np.array_equal(np.array(last), np.array(expected))


def test_animate_generation_rejects_empty_steps(tmp_path):
    maze, _ = _generated()
    with pytest.raises(ValueError):
        animate_generation(maze, [], tmp_path / "gen.gif")


def test_animate_generation_rejects_wrong_extension(tmp_path):
    maze, steps = _generated()
    with pytest.raises(ValueError):
        animate_generation(maze, steps, tmp_path / "gen.png")


def test_animate_generation_rejects_bad_max_frames(tmp_path):
    maze, steps = _generated()
    with pytest.raises(ValueError):
        animate_generation(maze, steps, tmp_path / "gen.gif", max_frames=0)


def test_animate_generation_rejects_non_adjacent_cells(tmp_path):
    maze = Maze(3, 3)
    with pytest.raises(ValueError):
        animate_generation(maze, [((0, 0), (2, 2))], tmp_path / "gen.gif")


def test_animate_generation_rejects_cell_outside_maze(tmp_path):
    maze = Maze(3, 3)
    with pytest.raises(ValueError):
        animate_generation(maze, [((0, 0), (-1, 0))], tmp_path / "gen.gif")