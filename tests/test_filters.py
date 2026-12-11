import numpy as np
from mazeart.art.filters import to_gray, resize_mean


def test_to_gray_shape():
    img = np.zeros((4, 6, 3), dtype=np.uint8)
    assert to_gray(img).shape == (4, 6)


def test_to_gray_white_and_black():
    white = np.full((2, 2, 3), 255, dtype=np.uint8)
    black = np.zeros((2, 2, 3), dtype=np.uint8)
    assert (to_gray(white) == 255).all()
    assert (to_gray(black) == 0).all()


def test_to_gray_green_brighter_than_blue():
    green = np.zeros((1, 1, 3), dtype=np.uint8)
    green[0, 0, 1] = 255
    blue = np.zeros((1, 1, 3), dtype=np.uint8)
    blue[0, 0, 2] = 255
    assert to_gray(green)[0, 0] > to_gray(blue)[0, 0]


def test_to_gray_ignores_alpha_and_accepts_gray():
    rgba = np.full((2, 2, 4), 200, dtype=np.uint8)
    assert to_gray(rgba).shape == (2, 2)
    gray = np.full((3, 3), 7, dtype=np.uint8)
    assert (to_gray(gray) == 7).all()


def test_resize_mean_averages_blocks():
    img = np.array([[0, 0, 10, 10],
                    [0, 0, 10, 10],
                    [20, 20, 30, 30],
                    [20, 20, 30, 30]], dtype=np.uint8)
    out = resize_mean(img, 2, 2)
    assert out.shape == (2, 2)
    assert (out == np.array([[0, 10], [20, 30]])).all()


def test_resize_mean_color_shape():
    img = np.zeros((10, 20, 3), dtype=np.uint8)
    assert resize_mean(img, 5, 4).shape == (5, 4, 3)


def test_resize_mean_upscale_does_not_crash():
    img = np.array([[5]], dtype=np.uint8)
    out = resize_mean(img, 3, 3)
    assert out.shape == (3, 3)
    assert (out == 5).all()