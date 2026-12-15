# AI interaction history

This file documents how the package was produced with a coding agent
(spec-driven development: [`SPEC.md`](../SPEC.md) was the input contract).

## How to read this file

1. **Input prompts** go to the agent in the order shown in section 1.
2. **Iteration trail** (section 2) is the real commit history of the repository:
   each fix or feature corresponds to one agent iteration.
3. **Corrections** (section 3) show concrete examples of what the agent fixed.

## 1. Input prompts

> TEAM TO FILL IN: paste your original prompts here verbatim (project idea, the
> spec prompt, per-module generation prompts), in chronological order. They were
> not stored in the repository, so they cannot be reconstructed from the code.

Prompt for the compliance pass (documentation and packaging), verbatim intent:

> Make the repository satisfy the course requirements: add a LICENSE, a spec file
> with requirements and code style, an English README with a Ukrainian title block,
> full English docstrings with usage examples for all public functions and classes,
> a notebook on real data, and a prompt history.

### Compliance pass done with a coding agent (Claude)

The final compliance pass was done with Claude (Anthropic) as a coding agent:
English docstrings with examples for the `art` modules, the README rewrite, the
demo notebook, the `mazeart._validation` helpers, argument validation in solvers,
benchmark and image modules, and `tests/test_validation_extra.py`. The team set the
requirements, kept the architecture in `SPEC.md` unchanged and reviewed the result.
Commits from this pass carry a `Co-Authored-By: Claude` trailer.

## 2. Iteration trail (git history)

- `7b86164` 2026-12-02: Initial commit
- `1d963d5` 2026-12-02: Initial project structure
- `7eb56b9` 2026-12-02: Add Maze class and function stubs
- `ca82f75` 2026-12-04: Add DFS, Prim generators and BFS, A* solvers
- `d2ac361` 2026-12-04: Add Kruskal generator (Union-Find) and Dijkstra solver
- `49d0be1` 2026-12-04: Add benchmark module for comparing algorithms
- `f718dc6` 2026-12-04: Add benchmark module for comparing algorithms
- `380f245` 2026-12-04: Add Maze.to_array, package exports and more tests
- `1de65df` 2026-12-04: Add Maze.to_array, package exports and more tests
- `07702ab` 2026-12-04: Add pyproject and array_to_image with tests
- `1bde7e2` 2026-12-05: Add save_png and draw_path with gradient
- `ec0840b` 2026-12-05: Add render_poster with stats
- `e073fd8` 2026-12-05: Add animate_generation (GIF of maze creation)
- `0170ccf` 2026-12-05: Add animate_solve (GIF of maze solving)
- `4f1aed2` 2026-12-05: Add CLI: mazeart generate / solve
- `4c480cb` 2026-12-05: Add README with examples and images
- `725d093` 2026-12-05: Add benchmark charts and algorithm comparison section
- `9f79d7e` 2026-12-05: Add core section to README
- `f1d8457` 2026-12-11: Add to_gray, resize_mean, image_to_weights and tests
- `2a03eb5` 2026-12-11: Add demo script for image-driven maze weights
- `c0bc1c4` 2026-12-11: Add pixelate filter and tests
- `bc20784` 2026-12-11: Add mosaic filter and tests
- `067c6ad` 2026-12-11: Add to_ascii filter, tests and filters demo
- `45d78fe` 2026-12-11: Add image maze section to README, scale demo filters
- `f5e4651` 2026-12-11: Add color_by_order: maze colored by generation step
- `a7679ce` 2026-12-13: Add tint: colour maze passages by image brightness
- `ae7a94c` 2026-12-13: Add 'image' command to CLI
- `f3fed0f` 2026-12-13: Add README section about tinted image mazes
- `2ab4b94` 2026-12-13: tint: replace Pillow convert/resize with to_gray and resize_mean
- `1bd31b0` 2026-12-13: Merge branch 'render-tests' into art-filters # Please enter a commit message to explain why this merge is necessary, # especially if it merges an updated upstream into a topic branch. # # Lines starting with '#' will be ignored, and an empty message aborts # the commit.
- `8e8d9da` 2026-12-13: Rename image sections, update project structure
- `a38e7ec` 2026-12-13: Restore heading for filters and weights section
- `02e4b02` 2026-12-13: Fill in module descriptions
- `955624b` 2026-12-13: Add color_by_order section to README
- `2b93be1` 2026-12-13: Add color_order image to README
- `1c5675d` 2026-12-13: demos: create test_circle.png when it is missing
- `d6f8db2` 2026-12-13: demo_filters: create test_circle.png when it is missing
- `3b64288` 2026-12-14: Fix duplicate mosaic, CLI errors, image cropping, README

## 3. Examples of agent corrections

| Commit | Problem | Fix |
|---|---|---|
| `3b64288` | duplicate mosaic, CLI errors, image cropping, README | consolidated in one "final fixes" iteration |
| `d6f8db2`, `1c5675d` | demo scripts failed when `test_circle.png` was missing | scripts now create the test image |
| compliance pass | 17 public objects without docstring, none with examples, Ukrainian docstrings, no LICENSE/spec/notebook | added English docstrings with doctests, LICENSE, SPEC.md, notebook |
