"""Argument validation of solvers, benchmark, image and chart helpers."""
import numpy as np
import pytest

from mazeart.art.charts import plot_generators, plot_solvers, save_benchmark_charts
from mazeart.art.filters import to_gray
from mazeart.art.image_maze import crop_to_aspect, image_to_weights, stretch_contrast
from mazeart.art.render import render_poster
from mazeart.art.tint import image_maze, load_gray, tint_array
from mazeart.maze import Maze, generate_dfs, solve_astar, solve_bfs, solve_dijkstra
from mazeart.maze.benchmark import compare_generators, compare_solvers, count_dead_ends, print_table


@pytest.fixture
def maze():
    m = Maze(4, 4)
    generate_dfs(m, seed=1)
    return m


@pytest.mark.parametrize("solver", [solve_bfs, solve_astar, solve_dijkstra])
def test_solvers_reject_non_maze(solver):
    with pytest.raises(TypeError):
        solver("maze")


def test_dijkstra_cost_validation(maze):
    with pytest.raises(TypeError):
        solve_dijkstra(maze, cost=[[1] * 4] * 4)
    with pytest.raises(ValueError):
        solve_dijkstra(maze, cost=np.ones((3, 3)))
    with pytest.raises(ValueError):
        solve_dijkstra(maze, cost=-np.ones((4, 4)))


def test_benchmark_validation(maze):
    with pytest.raises(TypeError):
        count_dead_ends("maze")
    with pytest.raises(ValueError):
        compare_generators(sizes=())
    with pytest.raises(TypeError):
        compare_solvers(sizes=[2.5])
    with pytest.raises(TypeError):
        compare_generators(seed="1")
    with pytest.raises(TypeError):
        print_table("rows")


def test_filters_and_image_validation():
    with pytest.raises(TypeError):
        to_gray([[1, 2], [3, 4]])
    with pytest.raises(ValueError):
        to_gray(np.zeros((2, 2, 2), dtype=np.uint8))
    with pytest.raises(ValueError):
        crop_to_aspect(np.zeros((4, 4)), 0, 2)
    with pytest.raises(TypeError):
        stretch_contrast([1, 2])
    with pytest.raises(ValueError):
        stretch_contrast(np.array([]))


def test_image_to_weights_validation(maze):
    with pytest.raises(TypeError):
        image_to_weights(np.zeros((4, 4)), "maze")
    with pytest.raises(TypeError):
        image_to_weights(5, maze)
    with pytest.raises(TypeError):
        image_to_weights(np.zeros((4, 4)), maze, invert="yes")


def test_render_poster_validation(maze):
    with pytest.raises(TypeError):
        render_poster("maze")
    with pytest.raises(TypeError):
        render_poster(maze, result="x")
    with pytest.raises(ValueError):
        render_poster(maze, scale=0)


def test_tint_validation(tmp_path):
    arr = np.zeros((5, 5), dtype=np.uint8)
    with pytest.raises(ValueError):
        tint_array(arr, np.zeros((3, 3)))
    with pytest.raises(ValueError):
        tint_array(arr, np.zeros((5, 5)), min_light=2.0)
    with pytest.raises(TypeError):
        tint_array(arr, np.zeros((5, 5)), invert=1)
    with pytest.raises(TypeError):
        load_gray("x.png", 5)
    with pytest.raises(ValueError):
        image_maze("x.png", algorithm="nope")


def test_chart_validation():
    with pytest.raises(TypeError):
        plot_generators("rows")
    with pytest.raises(ValueError):
        plot_solvers([], dpi=0)
    with pytest.raises(ValueError):
        save_benchmark_charts(sizes=[])
