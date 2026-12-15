**Предмет:** Спеціальні мови програмування
**Тема РР:** MazeArt: розробка та агентична генерація Python-пакету для генерації, розв'язування та візуалізації лабіринтів
**Виконавці / команда:** Параняк Ілона, Білик Анна, Лещенко Єлизавета  
**Кафедра:** інформаційних систем та мереж

---

# MazeArt

A Python library for **generating, solving and visualising mazes**. It ships three
generation algorithms (DFS, Prim, Kruskal), three solvers (BFS, A*, Dijkstra),
PNG rendering, posters, GIF animations and image-driven "portrait" mazes.

![Poster](docs/images/poster.png)

## Features

- Maze generation: `dfs`, `prim`, `kruskal` (reproducible with `seed`).
- Solving: `bfs`, `astar`, `dijkstra` (path, visited cells, step count, run time).
- PNG rendering with a colour gradient along the solution path.
- Posters with a title and statistics.
- GIF animations of generation and of solving.
- Image filters written with numpy only: grayscale, resize, pixel art, mosaic, ASCII.
- Image-driven mazes: a picture steers the generator and tints the passages.
- Benchmarks and comparison charts.
- A `mazeart` command-line tool.

## Installation

```bash
git clone https://github.com/lixvw/mazeart.git
cd mazeart
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -e .
```

For tests: `pip install -e ".[dev]"` and run `pytest`. For the notebook:
`pip install -e ".[notebook]"`.

## Quick start

```python
from mazeart.maze import Maze, generate_dfs, solve_astar
from mazeart.art.render import render_poster

maze = Maze(25, 25)
generate_dfs(maze, seed=1)        # carves the maze, returns the list of steps
result = solve_astar(maze)        # path, visited cells, step count, time
render_poster(maze, result, algorithm="A*", filename="out/poster.png")
```

Every public function and class has a docstring with runnable examples
(`pytest --doctest-modules mazeart`).

## Command line

```bash
mazeart generate --width 25 --height 25 --algorithm dfs --seed 1 --output out/maze.png --gif out/generation.gif
mazeart solve --width 25 --height 25 --algorithm dfs --seed 1 --solver astar --output out/solved.png --poster out/poster.png --gif out/solve.gif
mazeart image photo.png --algorithm kruskal --width 100 --height 100 --output out/tinted.png
```

`solve` rebuilds the maze from the same `--width`, `--height`, `--algorithm` and
`--seed`, so equal parameters give an equal maze. See `mazeart --help`.

| Option | Default | Meaning |
|---|---|---|
| `--width`, `--height` | 25 (80 for `image`) | size in cells (minimum 2) |
| `--algorithm` | dfs (prim for `image`) | generator: dfs, prim, kruskal |
| `--solver` | astar | solver: bfs, astar, dijkstra |
| `--seed` | random | reproducibility |
| `--scale` | 12 (8 for `image`) | pixels per array element |
| `--output` | `out/*.png` | output PNG |
| `--poster`, `--gif` | none | optional poster / animation |
| `--invert` | off | (`image` only) invert image brightness |

## Examples

| Maze | Solution |
|---|---|
| ![Maze](docs/images/maze.png) | ![Solution](docs/images/solved.png) |

Generation:

![Generation](docs/images/generation.gif)

Solving (visited cells fill in first, then the path is drawn):

![Solving](docs/images/solve.gif)

A worked example on real data (a photograph of ancient coins, benchmark
measurements) is in [`notebooks/mazeart_demo.ipynb`](notebooks/mazeart_demo.ipynb).

## Maze core (`mazeart.maze`)

Everything is implemented from scratch; only `numpy` is needed.

`Maze(width, height)` is a grid of cells. All walls start in place and a generator
removes them.

- A cell is a `(row, column)` tuple.
- `walls[r, c, d]` tells whether cell `(r, c)` has a wall in direction `d`:
  0 north, 1 east, 2 south, 3 west. `start = (0, 0)`, `end = (height - 1, width - 1)`.
- `neighbors(cell)` returns all in-grid neighbours; `open_neighbors(cell)` only the
  reachable ones.
- `remove_wall(a, b)` / `has_wall(a, b)` modify and inspect a wall between neighbours.

### Generators

All three produce a *perfect* maze: exactly one path between any two cells, no
loops, `width * height - 1` carved walls.

| Generator | Idea | Complexity | Character |
|---|---|---|---|
| `generate_dfs` | walk deep, backtrack at dead ends (stack) | O(n) | long winding corridors, few dead ends |
| `generate_prim` | grow from the start via a frontier heap | O(n log n) | many short branches |
| `generate_kruskal` | remove a wall if it joins two components (Union-Find) | O(E log E) | many short branches |

Signature: `generate_xxx(maze, weights=None, seed=None)`. `weights` is an optional
`(height, width)` array in 0..1 that biases the carving order; the return value is
the list of `(cell_a, cell_b)` steps used for animation.

### Solvers

| Solver | Idea |
|---|---|
| `solve_bfs` | breadth-first search, shortest path by step count |
| `solve_astar` | Dijkstra plus a Manhattan-distance heuristic, visits fewer cells |
| `solve_dijkstra` | cheapest path; optional `cost` array gives the entry cost of a cell |

All return a `SolveResult` with `path`, `visited`, `steps` and `elapsed`.

### The `to_array()` contract

`maze.to_array()` returns a `uint8` array of shape `(2*height + 1, 2*width + 1)`
with `1` = wall and `0` = passage. Cell `(r, c)` is pixel `(2r + 1, 2c + 1)`; the
passage between two neighbours is the pixel between them. All drawing code works
on this array.

## Image tools (`mazeart.art`)

`filters.py` implements grayscale (0.299 R + 0.587 G + 0.114 B), block-mean resize,
pixel art, mosaic and ASCII art in pure numpy. `image_to_weights(image, maze)`
converts a picture into generator weights: grayscale, centre crop to the maze
aspect ratio, block-mean downscale, contrast stretch, optional inversion. A smaller
weight means the wall is removed earlier.

`color_by_order(maze, steps)` colours passages by the step at which they were carved
(early dark, late bright), so the picture shows through the maze itself:

![Colour by order](docs/images/color_order.png)

The `image` command (and `mazeart.art.tint.image_maze`) tints the passages with the
picture's brightness while the walls stay dark:

| Normal | Inverted |
|---|---|
| ![](docs/image_maze_prim.png) | ![](docs/image_maze_inv.png) |

Findings from `scripts/demo_image_maze.py` (80x80 maze), correlation between a
cell's weight and its opening order:

| Algorithm | `invert=False` | `invert=True` |
|---|---|---|
| DFS | 0.25 | 0.01 |
| Prim | 0.69 | 0.78 |
| Kruskal | 0.53 | 0.50 |

DFS almost ignores the weights, Kruskal gives the cleanest silhouette, and `invert`
only mirrors which regions open first.

## Algorithm comparison

Produced by `mazeart.maze.benchmark` (one run per measurement, `seed=1`); charts
come from `python -m mazeart.art.charts`.

![Generators](docs/images/benchmark_generators.png)

![Solvers](docs/images/benchmark_solvers.png)

100x100 maze:

| Generator | Time, s | Dead ends |
|---|---|---|
| DFS | 0.0393 | 1012 |
| Prim | 0.0657 | 3084 |
| Kruskal | 0.0539 | 3089 |

Solving a 100x100 Kruskal maze:

| Solver | Visited cells | Time, s |
|---|---|---|
| BFS | 8707 | 0.0139 |
| A* | 4842 | 0.0120 |
| Dijkstra | 8717 | 0.0202 |

DFS yields about three times fewer dead ends and the longest solution path. A*
visits clearly fewer cells than BFS and Dijkstra on branching mazes; BFS and
Dijkstra visit nearly the same number because every step costs 1. Timings depend on
the machine; visited-cell and dead-end counts are deterministic for a fixed seed.

## Project structure

```text
mazeart/
  LICENSE
  README.md
  SPEC.md              requirements and code-style specification
  pyproject.toml
  mazeart/
    __init__.py
    cli.py             command line
    _validation.py     shared argument checks (raise TypeError or ValueError)
    maze/              grid.py, generators.py, solvers.py, benchmark.py
    art/               render.py, animate.py, solve_anim.py, charts.py,
                       filters.py, image_maze.py, tint.py, order_color.py
  tests/               pytest suite
  scripts/             demo scripts
  notebooks/           mazeart_demo.ipynb (real-data example)
  docs/                images, sample data, prompts.md (AI interaction history)
```

## Development process

The package was designed by the team and generated with a coding agent following
spec-driven development: [`SPEC.md`](SPEC.md) holds the requirements and style
rules, and [`docs/prompts.md`](docs/prompts.md) records the prompts and the
corrections made by the agent.

## Tests

```powershell
pip install -e ".[dev]"
pytest -q
```

All 142 tests pass. They cover the generators and solvers, `to_array()`,
the filters, image mazes, rendering, GIF animations, charts, the CLI
and input validation.

## Dependencies

numpy, Pillow, matplotlib (runtime); pytest (development); jupyter (optional, for
the notebook).

## License

MIT, see [LICENSE](LICENSE). The sample image `docs/data/coins.png` is a photograph of
ancient coins distributed with scikit-image (public domain, Wikimedia Commons).
