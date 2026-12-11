import numpy as np
import pytest

from mazeart.art.order_color import EARLY, LATE, WALL, color_by_order
from mazeart.maze import Maze, generate_dfs, generate_kruskal


def test_color_by_order_size():
    maze = Maze(5, 4)
    steps = generate_dfs(maze, seed=1)
    img = color_by_order(maze, steps, scale=3)
    assert img.size == ((2 * 5 + 1) * 3, (2 * 4 + 1) * 3)   # (ширина, висота)


def test_color_by_order_walls_keep_color():
    maze = Maze(6, 6)
    steps = generate_dfs(maze, seed=2)
    rgb = np.array(color_by_order(maze, steps, scale=1))
    arr = maze.to_array()
    assert (rgb[arr == 1] == WALL).all()


def test_color_by_order_start_early_and_last_late():
    maze = Maze(6, 6)
    steps = generate_dfs(maze, seed=3)
    rgb = np.array(color_by_order(maze, steps, scale=1))
    assert tuple(rgb[1, 1]) == EARLY
    b = steps[-1][1]
    assert tuple(rgb[2 * b[0] + 1, 2 * b[1] + 1]) == LATE


def test_color_by_order_works_for_kruskal():
    maze = Maze(8, 8)
    steps = generate_kruskal(maze, seed=1)
    rgb = np.array(color_by_order(maze, steps, scale=1))
    assert rgb.shape == (17, 17, 3)


def test_color_by_order_invalid_input():
    maze = Maze(3, 3)
    with pytest.raises(ValueError):
        color_by_order(maze, [])
    steps = generate_dfs(maze, seed=1)
    with pytest.raises(ValueError):
        color_by_order(maze, steps, scale=0)