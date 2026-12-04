"""Тести командного рядка mazeart.cli."""
import numpy as np
import pytest
from PIL import Image

from mazeart.cli import main


def _small(*extra):
    return ["--width", "8", "--height", "6", "--scale", "5", "--seed", "1", *extra]


def test_generate_creates_png_of_expected_size(tmp_path):
    out = tmp_path / "maze.png"
    assert main(["generate", *_small("--output", str(out))]) == 0
    assert Image.open(out).size == ((2 * 8 + 1) * 5, (2 * 6 + 1) * 5)


def test_generate_same_seed_gives_same_image(tmp_path):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    main(["generate", *_small("--output", str(a))])
    main(["generate", *_small("--output", str(b))])
    assert np.array_equal(np.array(Image.open(a)), np.array(Image.open(b)))


def test_generate_with_gif(tmp_path):
    gif = tmp_path / "gen.gif"
    main(["generate", *_small("--output", str(tmp_path / "m.png"), "--gif", str(gif))])
    assert gif.exists()


@pytest.mark.parametrize("algorithm", ["dfs", "prim", "kruskal"])
def test_generate_every_algorithm(tmp_path, algorithm):
    out = tmp_path / "maze.png"
    main(["generate", *_small("--algorithm", algorithm, "--output", str(out))])
    assert out.exists()


def test_solve_creates_png_and_prints_stats(tmp_path, capsys):
    out = tmp_path / "solved.png"
    assert main(["solve", *_small("--output", str(out))]) == 0
    assert out.exists()
    assert "Довжина шляху" in capsys.readouterr().out


def test_solve_with_poster_and_gif(tmp_path):
    poster, gif = tmp_path / "poster.png", tmp_path / "solve.gif"
    main(["solve", *_small("--output", str(tmp_path / "s.png"),
                           "--poster", str(poster), "--gif", str(gif))])
    assert poster.exists()
    assert gif.exists()


@pytest.mark.parametrize("solver", ["bfs", "astar", "dijkstra"])
def test_solve_every_solver(tmp_path, solver):
    out = tmp_path / "solved.png"
    main(["solve", *_small("--solver", solver, "--output", str(out))])
    assert out.exists()


def test_rejects_unknown_algorithm():
    with pytest.raises(SystemExit):
        main(["generate", "--algorithm", "magic"])


def test_rejects_too_small_width():
    with pytest.raises(SystemExit):
        main(["generate", "--width", "1"])


def test_requires_a_command():
    with pytest.raises(SystemExit):
        main([])