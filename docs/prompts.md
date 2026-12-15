# AI interaction history

This file documents how MazeArt was produced with coding agents. It is written
honestly: where the original prompts were not saved, the text says so and gives a
**reconstruction** of the instruction's content, never presented as a verbatim quote.

## How to read this file

1. **Method** (section 1): how the work was organised.
2. **Instructions per module** (section 2): the intent given to the agent for each
   part of the package. These are **reconstructions** based on `SPEC.md` and the
   git history, because the original chat prompts were not stored in the repository.
3. **Iteration trail** (section 3): the real commit history, one entry per iteration.
4. **Corrections** (section 4): concrete problems found after generation and how
   they were fixed, taken from the git history.
5. **Final compliance pass** (section 5): the last step, done with Claude.

## 1. Method

The team used a simplified spec-driven development (SDD) approach. The architecture,
the requirements, the error contract and the code style were decided by the team and
written in [`SPEC.md`](../SPEC.md). The coding agent generated code from these
decisions module by module (one module or a few functions per iteration), and the
team reviewed, ran the tests and asked for fixes. The agent was used only for code
generation; the architectural decisions were made by the team.

Work split (matches the git history):

| Area | Author | Modules |
|---|---|---|
| Maze core | Ilona Paraniak | `maze/grid.py`, `maze/generators.py`, `maze/solvers.py`, `maze/benchmark.py`, `art/tint.py`, CLI command `image` |
| Image filters and weights | Anna Bilyk | `art/filters.py`, `art/image_maze.py`, `art/order_color.py`, demo scripts |
| Rendering, animation, CLI, charts, README | Yelyzaveta Leshchenko | `art/render.py`, `art/animate.py`, `art/solve_anim.py`, `art/charts.py`, CLI commands `generate`, `solve`, README |

## 2. Instructions per module (reconstructed)

> NOTE: the original prompts were not saved. The texts below reproduce the **intent**
> of the instructions, reconstructed from `SPEC.md` and the commit history. They are
> not verbatim quotes.

### 2.1 Maze core (Ilona Paranyak)

> Create a Python package `mazeart` with a class `Maze(width, height)` that stores
> walls in a boolean array of shape `(height, width, 4)` (north, east, south, west).
> Add `neighbors`, `open_neighbors`, `remove_wall`, `has_wall` and `to_array()`,
> which returns a `uint8` array of shape `(2*height+1, 2*width+1)` with 1 for a wall
> and 0 for a passage. Implement perfect-maze generators DFS (stack), Prim (heap) and
> Kruskal (Union-Find with path compression and ranks). All generators take `seed`
> and an optional `weights` array and return the list of removed walls. Implement
> solvers BFS, A* (Manhattan heuristic) and Dijkstra that return a `SolveResult`
> with `path`, `visited`, `steps` and `elapsed`. Add a benchmark module that
> compares the algorithms.

Related commits: `7eb56b9`, `ca82f75`, `d2ac361`, `49d0be1`, `380f245`.

### 2.2 Image filters and weights (Anna Bilyk)

> Implement image filters from scratch with numpy only (no ready-made Pillow, OpenCV
> or scipy filters): `to_gray`, `resize_mean`, `pixelate`, `mosaic`, `to_ascii`.
> Add `image_to_weights(image, maze)` that converts a picture into a weights array
> for the generators: grayscale, centre crop to the maze proportions, block-mean
> resize, contrast stretch to 0..1, optional inversion. Add `color_by_order` that
> colours passages by the generation step. Add demo scripts and tests for each
> function.

Related commits: `f1d8457`, `c0bc1c4`, `bc20784`, `067c6ad`, `f5e4651`.

### 2.3 Rendering, animation, CLI and README (Yelyzaveta Leshchenko)

> Add `array_to_image`, `save_png` and `draw_path` (colour gradient from start to
> finish), `render_poster` with a title and statistics, `animate_generation` and
> `animate_solve` that save GIF animations, benchmark charts with matplotlib, and a
> command-line interface `mazeart generate` and `mazeart solve`. Write pytest tests
> for every module and a README with installation, usage and example images.

Related commits: `07702ab`, `1bde7e2`, `ec0840b`, `e073fd8`, `0170ccf`, `4f1aed2`,
`4c480cb`, `725d093`.

### 2.4 Image-tinted mazes and the `image` command (Ilona Paranyak)

> Add `tint`: colour the passages of a maze by the brightness of an input picture,
> keeping the walls dark. Add the `image` command to the CLI and a README section
> with examples.

Related commits: `a7679ce`, `ae7a94c`, `f3fed0f`.

## 3. Iteration trail (git history)

Each commit is one agent iteration followed by the team's review.

- `7b86164` 2026-12-02: Initial commit
- `1d963d5` 2026-12-02: Initial project structure
- `7eb56b9` 2026-12-02: Add Maze class and function stubs
- `ca82f75` 2026-12-04: Add DFS, Prim generators and BFS, A* solvers
- `d2ac361` 2026-12-04: Add Kruskal generator (Union-Find) and Dijkstra solver
- `49d0be1` 2026-12-04: Add benchmark module for comparing algorithms
- `380f245` 2026-12-04: Add Maze.to_array, package exports and more tests
- `07702ab` 2026-12-04: Add pyproject and array_to_image with tests
- `1bde7e2` 2026-12-05: Add save_png and draw_path with gradient
- `ec0840b` 2026-12-05: Add render_poster with stats
- `e073fd8` 2026-12-05: Add animate_generation (GIF of maze creation)
- `0170ccf` 2026-12-05: Add animate_solve (GIF of maze solving)
- `4f1aed2` 2026-12-05: Add CLI: mazeart generate / solve
- `4c480cb` 2026-12-05: Add README with examples and images
- `725d093` 2026-12-05: Add benchmark charts and algorithm comparison section
- `f1d8457` 2026-12-11: Add to_gray, resize_mean, image_to_weights and tests
- `2a03eb5` 2026-12-11: Add demo script for image-driven maze weights
- `c0bc1c4` 2026-12-11: Add pixelate filter and tests
- `bc20784` 2026-12-11: Add mosaic filter and tests
- `067c6ad` 2026-12-11: Add to_ascii filter, tests and filters demo
- `f5e4651` 2026-12-11: Add color_by_order: maze coloured by generation step
- `a7679ce` 2026-12-13: Add tint: colour maze passages by image brightness
- `ae7a94c` 2026-12-13: Add 'image' command to CLI
- `2ab4b94` 2026-12-13: tint: replace Pillow convert/resize with to_gray and resize_mean
- `3b64288` 2026-12-14: Fix duplicate mosaic, CLI errors, image cropping, README
- `c906fa0` 2026-12-15: Add project specification
- `85bb0a5` 2026-12-15: Add input validation and English docstrings with examples to grid and generators
- `4a969c0` 2026-12-15: Compliance pass: README, notebook, docstrings, validation

## 4. Examples of corrections

| Commit | Problem found | Fix |
|---|---|---|
| `2ab4b94` | `tint` used ready-made Pillow `convert`/`resize`, which contradicts the requirement that filters are written with numpy only | replaced with the project's own `to_gray` and `resize_mean` |
| `d6f8db2`, `1c5675d` | demo scripts failed when `test_circle.png` was missing | scripts now create the test image when it is missing |
| `3b64288` | duplicate mosaic function, wrong CLI error handling, image cropping errors, README inaccuracies | fixed in one "final fixes" iteration |
| `85bb0a5` | grid and generators had no argument checks and Ukrainian docstrings | added `TypeError`/`ValueError` validation and English docstrings with examples |
| compliance pass | public objects without docstring examples, no argument checks in solvers, benchmark and image modules, no notebook | added docstrings with doctests, shared validation helpers, `tests/test_validation_extra.py` and the demo notebook |

> TEAM: if you still have any real chat fragments with the agent (even partial),
> paste them verbatim here, under the matching module in section 2, and mark them
> "original". Real fragments are always better than reconstructions.

## 5. Final compliance pass (Claude)

The last step, bringing the repository in line with the course requirements, was
done with Claude (Anthropic) as a coding agent: the English README with a Ukrainian
title block, the demo notebook on real data, English docstrings with examples for the
`art` modules, the shared validation helpers (`mazeart/_validation.py`), argument
validation in the solvers, benchmark and image modules, and the tests for them.
The team defined the requirements, kept the architecture in `SPEC.md` unchanged and
reviewed the result. Commits of this step carry a `Co-Authored-By: Claude` trailer
where the agent was used.

Instruction for this step (summary of intent):

> Make the repository satisfy the course requirements: add a LICENSE, a spec file
> with requirements and code style, an English README with a Ukrainian title block,
> full English docstrings with usage examples for all public functions and classes,
> argument validation that raises TypeError or ValueError, a notebook on real data,
> and a prompt history.
