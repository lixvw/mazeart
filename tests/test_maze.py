import pytest

from mazeart.maze.grid import Maze
from mazeart.maze.generators import generate_dfs, generate_prim, generate_kruskal
from mazeart.maze.solvers import solve_bfs, solve_astar, solve_dijkstra

GENERATORS = (generate_dfs, generate_prim, generate_kruskal)
SOLVERS = (solve_bfs, solve_astar, solve_dijkstra)


def test_generators_make_perfect_maze():
    for gen in GENERATORS:
        m = Maze(10, 8)
        steps = gen(m, seed=1)
        assert len(steps) == 10 * 8 - 1   # ідеальний лабіринт: дерево


def test_solvers_find_path():
    for gen in GENERATORS:
        m = Maze(15, 15)
        gen(m, seed=2)
        for solve in SOLVERS:
            res = solve(m)
            assert res.path[0] == m.start and res.path[-1] == m.end


def test_solvers_agree():
    m = Maze(20, 20)
    generate_kruskal(m, seed=3)
    lengths = {len(s(m).path) for s in SOLVERS}
    assert len(lengths) == 1

def test_to_array_shape_and_borders():
    m = Maze(5, 4)
    generate_dfs(m, seed=1)
    arr = m.to_array()
    assert arr.shape == (2 * 4 + 1, 2 * 5 + 1)
    assert arr[0].all() and arr[-1].all() and arr[:, 0].all() and arr[:, -1].all()


def test_to_array_passages_count():
    m = Maze(6, 6)
    generate_prim(m, seed=2)
    arr = m.to_array()
    # 36 клітинок + 35 проходів (дерево) = 71 вільний піксель
    assert int((arr == 0).sum()) == 36 + 35


def test_maze_rejects_empty_size():
    with pytest.raises(ValueError):
        Maze(0, 5)


def test_package_import():
    from mazeart.maze import Maze as M, generate_kruskal, solve_dijkstra
    assert M is Maze
