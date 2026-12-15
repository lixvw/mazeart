"""Comparison charts for the benchmark results (matplotlib)."""
from __future__ import annotations

from pathlib import Path

from matplotlib.figure import Figure

from mazeart.maze.benchmark import compare_generators, compare_solvers
from mazeart._validation import check_array, check_bool, check_int, check_rows, check_seed, check_sizes

COLORS = ["#1a1a2e", "#e4572e", "#2e86ab", "#f2a541"]  # кольори стовпчиків


def _aggregate(rows: list[dict], group_key: str, series_key: str, value_key: str):
    """Average ``value_key`` over rows grouped by ``group_key`` and ``series_key``."""
    if not rows:
        raise ValueError("Немає даних для графіка")
    groups = list(dict.fromkeys(r[group_key] for r in rows))
    series = list(dict.fromkeys(r[series_key] for r in rows))
    table = {}
    for s in series:
        values = []
        for g in groups:
            found = [r[value_key] for r in rows
                     if r[group_key] == g and r[series_key] == s]
            values.append(sum(found) / len(found) if found else 0.0)
        table[s] = values
    return groups, table


def _draw_bars(ax, groups, table, title: str, ylabel: str) -> None:
    """Draw grouped bars of ``table`` on a single axes."""
    n = len(table)
    width = 0.8 / n
    for i, (name, values) in enumerate(table.items()):
        xs = [k + (i - (n - 1) / 2) * width for k in range(len(groups))]
        ax.bar(xs, values, width, label=name, color=COLORS[i % len(COLORS)])
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(groups)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    ax.legend()


def _comparison_figure(rows, series_key, panels, suptitle, filename, dpi) -> Figure:
    """Build a multi-panel bar-chart figure and optionally save it."""
    fig = Figure(figsize=(11, 4.5), facecolor="white")
    axes = fig.subplots(1, len(panels), squeeze=False)[0]
    for ax, (value_key, title, ylabel) in zip(axes, panels):
        groups, table = _aggregate(rows, "size", series_key, value_key)
        _draw_bars(ax, groups, table, title, ylabel)
    fig.suptitle(suptitle, fontsize=14, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    if filename is not None:
        out = Path(filename)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=dpi)
    return fig


def plot_generators(rows: list[dict], filename=None, dpi: int = 120) -> Figure:
    """Plot generator comparison: dead ends and generation time.

    Args:
        rows (list[dict]): Rows from :func:`mazeart.maze.benchmark.compare_generators`.
        filename (str | pathlib.Path | None): If given, the figure is saved there.
        dpi (int): Resolution used when saving.

    Returns:
        matplotlib.figure.Figure: Figure with two panels.

    Raises:
        ValueError: If ``rows`` is empty.

    Examples:
        >>> from mazeart.maze.benchmark import compare_generators
        >>> from mazeart.art.charts import plot_generators
        >>> fig = plot_generators(compare_generators(sizes=(5,), seed=1))
        >>> len(fig.axes)
        2
    """
    check_rows(rows)
    check_int(dpi, "dpi", minimum=1)
    panels = [
        ("dead_ends", "Глухі кути", "кількість"),
        ("time_s", "Час генерації", "секунди"),
    ]
    return _comparison_figure(rows, "generator", panels,
                              "Порівняння генераторів", filename, dpi)


def plot_solvers(rows: list[dict], filename=None, dpi: int = 120) -> Figure:
    """Plot solver comparison: visited cells and solving time.

    Values are averaged over the maze types present in ``rows``.

    Args:
        rows (list[dict]): Rows from :func:`mazeart.maze.benchmark.compare_solvers`.
        filename (str | pathlib.Path | None): If given, the figure is saved there.
        dpi (int): Resolution used when saving.

    Returns:
        matplotlib.figure.Figure: Figure with two panels.

    Raises:
        ValueError: If ``rows`` is empty.

    Examples:
        >>> from mazeart.maze.benchmark import compare_solvers
        >>> from mazeart.art.charts import plot_solvers
        >>> fig = plot_solvers(compare_solvers(sizes=(5,), seed=1))
        >>> len(fig.axes)
        2
    """
    check_rows(rows)
    check_int(dpi, "dpi", minimum=1)
    panels = [
        ("visited", "Відвідано клітинок (середнє)", "клітинок"),
        ("time_s", "Час розв'язування (середнє)", "секунди"),
    ]
    return _comparison_figure(rows, "solver", panels,
                              "Порівняння розв'язувачів", filename, dpi)


def save_benchmark_charts(output_dir="docs/images", sizes=(20, 50, 100),
                          seed: int = 1) -> list[Path]:
    """Run the benchmarks and save both comparison charts.

    Args:
        output_dir (str | pathlib.Path): Folder for the PNG files.
        sizes (Iterable[int]): Side lengths of the square mazes to test.
        seed (int): Seed shared by all runs.

    Returns:
        list[pathlib.Path]: Paths of the generator and solver charts.

    Raises:
        TypeError: If ``sizes`` or ``seed`` has the wrong type.
        ValueError: If ``sizes`` is empty or has an item below 1.

    Examples:
        >>> import tempfile
        >>> from mazeart.art.charts import save_benchmark_charts
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     [p.name for p in save_benchmark_charts(tmp, sizes=(5,))]
        ['benchmark_generators.png', 'benchmark_solvers.png']
    """
    check_sizes(sizes)
    check_seed(seed)
    out = Path(output_dir)
    gen_path = out / "benchmark_generators.png"
    solve_path = out / "benchmark_solvers.png"
    plot_generators(compare_generators(sizes=sizes, seed=seed), gen_path)
    plot_solvers(compare_solvers(sizes=sizes, seed=seed), solve_path)
    return [gen_path, solve_path]


if __name__ == "__main__":
    for p in save_benchmark_charts():
        print(f"Збережено: {p}")