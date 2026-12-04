"""Графіки порівняння алгоритмів (matplotlib)."""
from __future__ import annotations

from pathlib import Path

from matplotlib.figure import Figure

from mazeart.maze.benchmark import compare_generators, compare_solvers

COLORS = ["#1a1a2e", "#e4572e", "#2e86ab", "#f2a541"]  # кольори стовпчиків


def _aggregate(rows: list[dict], group_key: str, series_key: str, value_key: str):
    """Групує рядки benchmark у таблицю для стовпчикової діаграми.

    Повертає (groups, table): groups це підписи по осі X (наприклад розміри),
    table це {назва_серії: [середнє значення для кожної групи]}.
    """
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
    """Малює згруповані стовпчики на одній панелі."""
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
    """Збирає фігуру з кількох панелей і за потреби зберігає її."""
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
    """Графік порівняння генераторів: глухі кути й час (рядки з compare_generators)."""
    panels = [
        ("dead_ends", "Глухі кути", "кількість"),
        ("time_s", "Час генерації", "секунди"),
    ]
    return _comparison_figure(rows, "generator", panels,
                              "Порівняння генераторів", filename, dpi)


def plot_solvers(rows: list[dict], filename=None, dpi: int = 120) -> Figure:
    """Графік порівняння розв'язувачів: відвідані клітинки й час (compare_solvers).

    Значення усереднені за трьома типами лабіринтів (DFS, Prim, Kruskal).
    """
    panels = [
        ("visited", "Відвідано клітинок (середнє)", "клітинок"),
        ("time_s", "Час розв'язування (середнє)", "секунди"),
    ]
    return _comparison_figure(rows, "solver", panels,
                              "Порівняння розв'язувачів", filename, dpi)


def save_benchmark_charts(output_dir="docs/images", sizes=(20, 50, 100),
                          seed: int = 1) -> list[Path]:
    """Запускає benchmark і зберігає два графіки в output_dir."""
    out = Path(output_dir)
    gen_path = out / "benchmark_generators.png"
    solve_path = out / "benchmark_solvers.png"
    plot_generators(compare_generators(sizes=sizes, seed=seed), gen_path)
    plot_solvers(compare_solvers(sizes=sizes, seed=seed), solve_path)
    return [gen_path, solve_path]


if __name__ == "__main__":
    for p in save_benchmark_charts():
        print(f"Збережено: {p}")