import numpy as np
import pytest
from PIL import Image

from mazeart.art.image_maze import (
    crop_to_aspect,
    image_to_weights,
    load_image,
    stretch_contrast,
)
from mazeart.maze import Maze, generate_dfs


def test_load_image_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_image(tmp_path / "no_such.png")


def test_load_image_not_an_image(tmp_path):
    fake = tmp_path / "fake.png"
    fake.write_bytes(b"this is not an image")
    with pytest.raises(ValueError):
        load_image(fake)


def test_load_image_gray_becomes_rgb(tmp_path):
    path = tmp_path / "gray.png"
    Image.fromarray(np.full((3, 4), 100, dtype=np.uint8)).save(path)
    img = load_image(path)
    assert img.shape == (3, 4, 3)
    assert (img == 100).all()


def test_load_image_transparent_becomes_white(tmp_path):
    path = tmp_path / "alpha.png"
    rgba = np.array([[[0, 0, 0, 0], [10, 20, 30, 255]]], dtype=np.uint8)
    Image.fromarray(rgba).save(path)
    img = load_image(path)
    assert tuple(img[0, 0]) == (255, 255, 255)
    assert tuple(img[0, 1]) == (10, 20, 30)


def test_crop_wide_image_keeps_center():
    img = np.tile(np.arange(100), (50, 1))   # 50 рядків, 100 стовпців
    out = crop_to_aspect(img, 1, 1)
    assert out.shape == (50, 50)
    assert out[0, 0] == 25 and out[0, -1] == 74


def test_crop_tall_image():
    img = np.zeros((100, 50), dtype=np.uint8)
    assert crop_to_aspect(img, 1, 1).shape == (50, 50)


def test_crop_already_right_ratio_unchanged():
    img = np.zeros((30, 40), dtype=np.uint8)
    assert crop_to_aspect(img, 4, 3).shape == (30, 40)


def test_stretch_contrast_range():
    out = stretch_contrast(np.array([[50.0, 100.0], [150.0, 200.0]]))
    assert out.min() == 0.0 and out.max() == 1.0


def test_stretch_contrast_flat_image():
    out = stretch_contrast(np.full((3, 3), 77.0))
    assert (out == 0).all()


def test_weights_shape_matches_maze_not_square():
    maze = Maze(width=6, height=4)
    img = np.random.default_rng(0).integers(0, 256, (20, 20, 3), dtype=np.uint8)
    weights = image_to_weights(img, maze)
    assert weights.shape == (4, 6)       # (height, width)!


def test_weights_dark_is_small_and_invert_flips():
    maze = Maze(width=4, height=4)
    img = np.zeros((8, 8, 3), dtype=np.uint8)
    img[:, 4:] = 255                     # ліва половина чорна, права біла
    weights = image_to_weights(img, maze)
    assert (weights[:, :2] == 0).all()
    assert (weights[:, 2:] == 1).all()
    flipped = image_to_weights(img, maze, invert=True)
    assert np.allclose(flipped, 1 - weights)


def test_weights_work_with_generator():
    maze = Maze(width=10, height=8)
    img = np.random.default_rng(1).integers(0, 256, (30, 30, 3), dtype=np.uint8)
    weights = image_to_weights(img, maze)
    steps = generate_dfs(maze, weights=weights, seed=1)
    assert len(steps) == 10 * 8 - 1      # остовне дерево: клітинок мінус 1