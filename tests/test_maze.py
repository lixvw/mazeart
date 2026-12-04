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