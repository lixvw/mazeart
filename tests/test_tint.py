import numpy as np
from mazeart.art.tint import tint_array, WALL_COLOR


def test_tint_array_shape_and_walls():
    maze_arr = np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], dtype=np.uint8)
    gray = np.ones((3, 3))
    rgb = tint_array(maze_arr, gray)
    assert rgb.shape == (3, 3, 3)
    assert tuple(rgb[0, 0]) == WALL_COLOR
    assert rgb[1, 1, 0] == 255


def test_tint_array_invert_darkens_bright_pixels():
    maze_arr = np.zeros((1, 2), dtype=np.uint8)
    gray = np.array([[0.0, 1.0]])
    normal = tint_array(maze_arr, gray)
    inv = tint_array(maze_arr, gray, invert=True)
    assert normal[0, 0, 0] < normal[0, 1, 0]
    assert inv[0, 0, 0] > inv[0, 1, 0]
