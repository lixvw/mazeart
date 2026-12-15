import numpy as np
import pytest

from mazeart.maze import (
    Maze, UnionFind, generate_dfs, generate_kruskal, generate_prim,
)

GENERATORS = (generate_dfs, generate_prim, generate_kruskal)


@pytest.mark.parametrize("width, height", [(0, 5), (5, 0), (0, 0), (-3, 4)])
def test_maze_rejects_small_size(width, height):
    with pytest.raises(ValueError):
        Maze(width, height)


@pytest.mark.parametrize("width, height", [(3.5, 4), ("3", 4), (None, 4), (True, 4)])
def test_maze_rejects_wrong_type(width, height):
    with pytest.raises(TypeError):
        Maze(width, height)


def test_neighbors_checks_cell():
    maze = Maze(3, 3)
    with pytest.raises(ValueError):
        maze.neighbors((5, 5))
    with pytest.raises(TypeError):
        maze.neighbors("a")
    with pytest.raises(TypeError):
        maze.open_neighbors((0.5, 1))


def test_remove_wall_requires_adjacent_cells():
    maze = Maze(3, 3)
    with pytest.raises(ValueError):
        maze.remove_wall((0, 0), (1, 1))
    with pytest.raises(ValueError):
        maze.remove_wall((0, 0), (0, 0))
    with pytest.raises(ValueError):
        maze.has_wall((0, 0), (0, 5))


@pytest.mark.parametrize("gen", GENERATORS)
def test_generators_validate_arguments(gen):
    maze = Maze(4, 3)
    with pytest.raises(TypeError):
        gen("not a maze")
    with pytest.raises(TypeError):
        gen(maze, seed="1")
    with pytest.raises(ValueError):
        gen(maze, weights=np.zeros((2, 2)))
    with pytest.raises(ValueError):
        gen(maze, weights=np.full((3, 4), 2.0))
    with pytest.raises(ValueError):
        gen(maze, weights=np.full((3, 4), np.nan))


@pytest.mark.parametrize("gen", GENERATORS)
def test_generators_accept_valid_weights(gen):
    maze = Maze(4, 3)
    weights = np.random.default_rng(0).random((3, 4))
    assert len(gen(maze, weights=weights, seed=1)) == 4 * 3 - 1


def test_union_find_validates_arguments():
    with pytest.raises(ValueError):
        UnionFind(0)
    with pytest.raises(TypeError):
        UnionFind("3")
    uf = UnionFind(3)
    with pytest.raises(ValueError):
        uf.find(5)
    with pytest.raises(TypeError):
        uf.union(0, "1")
