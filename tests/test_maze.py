from mazeart.maze.grid import Maze
from mazeart.maze.generators import generate_dfs, generate_prim
from mazeart.maze.solvers import solve_bfs, solve_astar


def test_generators_make_perfect_maze():
    for gen in (generate_dfs, generate_prim):
        m = Maze(10, 8)
        steps = gen(m, seed=1)
        assert len(steps) == 10 * 8 - 1   # ідеальний лабіринт: дерево


def test_solvers_find_path():
    for gen in (generate_dfs, generate_prim):
        m = Maze(15, 15)
        gen(m, seed=2)
        for solve in (solve_bfs, solve_astar):
            res = solve(m)
            assert res.path[0] == m.start and res.path[-1] == m.end