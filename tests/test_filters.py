import numpy as np
import pytest

from mazeart.art.filters import to_gray, resize_mean, pixelate, mosaic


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


def test_pixelate_keeps_shape_and_dtype():
    img = np.random.default_rng(0).integers(0, 256, (10, 13, 3), dtype=np.uint8)
    out = pixelate(img, block=4)
    assert out.shape == img.shape
    assert out.dtype == np.uint8


def test_pixelate_blocks_are_flat():
    img = np.arange(64, dtype=np.uint8).reshape(8, 8)
    out = pixelate(img, block=4)
    assert (out[:4, :4] == out[0, 0]).all()
    assert (out[4:, 4:] == out[4, 4]).all()


def test_pixelate_block_value_is_mean():
    img = np.array([[0, 10], [20, 30]], dtype=np.uint8)
    out = pixelate(img, block=2)
    assert (out == 15).all()


def test_pixelate_block_one_is_identity():
    img = np.random.default_rng(1).integers(0, 256, (5, 5, 3), dtype=np.uint8)
    assert (pixelate(img, block=1) == img).all()


def test_pixelate_invalid_block():
    with pytest.raises(ValueError):
        pixelate(np.zeros((4, 4), dtype=np.uint8), block=0)

def test_mosaic_keeps_shape_and_dtype():
    img = np.random.default_rng(2).integers(0, 256, (12, 15, 3), dtype=np.uint8)
    out = mosaic(img, tile=5, gap=1)
    assert out.shape == img.shape
    assert out.dtype == np.uint8


def test_mosaic_has_grout_lines():
    img = np.full((8, 8), 200, dtype=np.uint8)
    out = mosaic(img, tile=4, gap=1, grout=0)
    assert (out[3, :] == 0).all()
    assert (out[:, 3] == 0).all()
    assert out[0, 0] == 200


def test_mosaic_gap_zero_equals_pixelate():
    img = np.random.default_rng(3).integers(0, 256, (8, 8), dtype=np.uint8)
    assert (mosaic(img, tile=4, gap=0) == pixelate(img, block=4)).all()


def test_mosaic_invalid_parameters():
    img = np.zeros((8, 8), dtype=np.uint8)
    with pytest.raises(ValueError):
        mosaic(img, tile=1)
    with pytest.raises(ValueError):
        mosaic(img, tile=4, gap=4)
