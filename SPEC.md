# MazeArt: Project Specification

- **Course:** Special Programming Languages (Department of Information Systems and Networks)
- **Topic:** MazeArt, a Python package for generating, solving and visualising mazes
- **Team:** Ilona Paranyak (lixvw, maze core), annwkti (image filters and image-based weights), rizik7 (rendering, animation, CLI, tests, README)

## 1. Goal and domain

MazeArt is a Python package that generates perfect mazes, solves them with several
graph-search algorithms, compares the algorithms and turns the results into images,
posters and GIF animations. A maze can also be coloured by the brightness of an input
image. The topic belongs to discrete mathematics (graphs, spanning trees),
algorithm analysis and data visualisation.

## 2. Architecture

- `mazeart.maze`: core. `grid.py` (class `Maze`), `generators.py` (DFS, Prim, Kruskal,
  class `UnionFind`), `solvers.py` (BFS, A*, Dijkstra, dataclass `SolveResult`),
  `benchmark.py` (algorithm comparison).
- `mazeart.art`: images. `filters.py` (grayscale, resize, pixelate, mosaic, ASCII, written
  with numpy only), `image_maze.py` (image to a weights array), `order_color.py`
  (colouring by generation step), `tint.py` (colouring passages by image brightness),
  `render.py` (PNG, path gradient, poster), `animate.py` and `solve_anim.py` (GIF),
  `charts.py` (benchmark charts).
- `mazeart.cli`: command line (`generate`, `solve`, `image`).
- `tests/`: pytest tests. `scripts/`: demos. `docs/`: images for the README.

Contract between modules: `Maze.to_array()` returns a `uint8` array of shape
`(2*height+1, 2*width+1)` (1 = wall, 0 = passage). Generators accept an optional
`weights` array of shape `(height, width)` with values in `[0, 1]`, `seed` and return
the list of removed walls. Solvers return a `SolveResult` (`path`, `visited`, `steps`,
`elapsed`).

## 3. Functional requirements

1. Three generation algorithms producing perfect mazes (`width*height - 1` removed walls).
2. Three solving algorithms returning a path of equal length on a perfect maze.
3. Reproducible results through `seed`.
4. Image filters implemented from scratch with numpy (no ready-made Pillow/OpenCV filters).
5. Conversion of an image to `weights`, optional inversion.
6. Maze rendering to PNG, path drawn with a colour gradient, poster with statistics.
7. GIF animation of generation and of solving.
8. Benchmark of generators and solvers with tables and charts.
9. Command line interface with the commands `generate`, `solve`, `image`.

## 4. Quality requirements

- **Input validation.** Every public function and method checks its arguments and raises
  `TypeError` for a wrong type and `ValueError` for a wrong value (for example, a maze
  size below 1, an unknown algorithm name, an array of the wrong shape).
- **Docstrings.** Every public class, method and function has a complete Google-style
  docstring (summary, `Args`, `Returns`, `Raises`) with an `Example` that can be run.
  Private helpers have a one-line docstring.
- **Style.** PEP 8, type hints on all public signatures, descriptive names, no wildcard
  imports. Code and docstrings are in English.
- **Paradigms.** Object-oriented parts (`Maze`, `UnionFind`, `SolveResult`) are combined
  with pure functions, generators and higher-order functions (algorithm registries).
- **Libraries.** numpy, Pillow (reading and saving files only), matplotlib (charts).
- **Tests.** pytest, every module has tests, including error cases.
- **Packaging.** `pyproject.toml`, installation with `pip install -e .`, `__init__.py`
  files that export the public API, absolute imports inside the package.
- **Documentation.** `README.md` starts with a header block (course, topic, team) and the
  rest is in English: description, installation, usage, API overview, examples.
  A Jupyter notebook shows the package on real data.
- **License.** MIT (`LICENSE`).

## 4.1 Error contract

Invalid type: `TypeError`. Invalid value or shape: `ValueError`. Files that cannot be
read or written: `OSError` is propagated. Nothing is silently ignored.

## 5. Out of scope

Weighted or non-grid mazes, 3D mazes, interactive GUI.

## 6. Acceptance criteria

`pip install -e .` and `pytest` pass on a clean clone; `mazeart generate`, `mazeart solve`
and `mazeart image` run without errors; the notebook runs from top to bottom.
