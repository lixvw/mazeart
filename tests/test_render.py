"""Тести модуля mazeart.art.render."""
import numpy as np
import pytest
from PIL import Image

from mazeart.maze import Maze, generate_dfs
from mazeart.art.render import array_to_image, WALL_COLOR, PASSAGE_COLOR


def test_array_to_image_returns_pil_image():
    arr = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    img = array_to_image(arr)
    assert isinstance(img, Image.Image)


def test_array_to_image_size_is_scaled():
    arr = np.ones((7, 9), dtype=np.uint8)   # 7 рядків, 9 стовпців
    img = array_to_image(arr, scale=5)
    # У Pillow size = (ширина, висота) = (9*5, 7*5)
    assert img.size == (45, 35)


def test_array_to_image_colors():
    arr = np.array([[1, 0]], dtype=np.uint8)   # стіна, прохід
    img = array_to_image(arr, scale=3)
    assert img.getpixel((0, 0)) == WALL_COLOR       # перша точка: стіна
    assert img.getpixel((3, 0)) == PASSAGE_COLOR    # x=3 уже друга точка: прохід


def test_array_to_image_rejects_bad_scale():
    arr = np.ones((3, 3), dtype=np.uint8)
    with pytest.raises(ValueError):
        array_to_image(arr, scale=0)


def test_array_to_image_rejects_non_2d():
    with pytest.raises(ValueError):
        array_to_image(np.ones((3, 3, 3), dtype=np.uint8))


def test_array_to_image_with_real_maze():
    maze = Maze(6, 4)                      # ширина 6, висота 4
    generate_dfs(maze, seed=1)
    img = array_to_image(maze.to_array(), scale=4)
    assert img.size == ((2 * 6 + 1) * 4, (2 * 4 + 1) * 4)