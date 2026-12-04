"""Тести модуля mazeart.art.charts."""
import pytest
from matplotlib.figure import Figure
from PIL import Image

from mazeart.art.charts import (
    _aggregate,
    plot_generators,
    plot_solvers,
    save_benchmark_charts,
)

GEN_ROWS = [
    {"size": "10x10", "generator": "DFS", "time_s": 0.01, "dead_ends": 5},
    {"size": "10x10", "generator": "Prim", "time_s": 0.02, "dead_ends": 9},
    {"size": "20x20", "generator": "DFS", "time_s": 0.03, "dead_ends": 20},
    {"size": "20x20", "generator": "Prim", "time_s": 0.04, "dead_ends": 35},
]

SOLVE_ROWS = [
    {"size": "10x10", "maze": "DFS", "solver": "BFS",
     "visited": 100, "path_len": 10, "time_s": 0.001},
    {"size": "10x10", "maze": "Prim", "solver": "BFS",
     "visited": 300, "path_len": 10, "time_s": 0.003},
    {"size": "10x10", "maze": "DFS", "solver": "A*",
     "visited": 50, "path_len": 10, "time_s": 0.001},
    {"size": "10x10", "maze": "Prim", "solver": "A*",
     "visited": 150, "path_len": 10, "time_s": 0.002},
]


def test_aggregate_averages_over_maze_types():
    groups, table = _aggregate(SOLVE_ROWS, "size", "solver", "visited")
    assert groups == ["10x10"]
    assert table == {"BFS": [200.0], "A*": [100.0]}


def test_aggregate_keeps_group_order():
    groups, table = _aggregate(GEN_ROWS, "size", "generator", "dead_ends")
    assert groups == ["10x10", "20x20"]
    assert table["DFS"] == [5, 20]
    assert table["Prim"] == [9, 35]


def test_plot_generators_has_two_panels():
    fig = plot_generators(GEN_ROWS)
    assert isinstance(fig, Figure)
    assert len(fig.axes) == 2
    assert fig.axes[0].get_title() == "Глухі кути"


def test_plot_solvers_saves_file_with_expected_size(tmp_path):
    out = tmp_path / "charts" / "solvers.png"
    plot_solvers(SOLVE_ROWS, out, dpi=50)
    assert out.exists()
    # Фігура 11x4.5 дюймів при 50 dpi дає 550x225 пікселів
    assert Image.open(out).size == (550, 225)


def test_plots_reject_empty_rows():
    with pytest.raises(ValueError):
        plot_generators([])
    with pytest.raises(ValueError):
        plot_solvers([])


def test_save_benchmark_charts_creates_both_files(tmp_path):
    paths = save_benchmark_charts(tmp_path, sizes=(5, 6), seed=1)
    assert len(paths) == 2
    assert all(p.exists() for p in paths)