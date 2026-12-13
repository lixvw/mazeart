import numpy as np
import pytest

from mazeart.art.filters import to_ascii


def test_ascii_size_keeps_aspect():
    img = np.zeros((40, 80), dtype=np.uint8)
    lines = to_ascii(img, cols=20).split("\n")
    assert len(lines) == 5                    # round(20 * 40 / 80 * 0.5)
    assert all(len(line) == 20 for line in lines)


def test_ascii_black_and_white():
    black = np.zeros((10, 10), dtype=np.uint8)
    white = np.full((10, 10), 255, dtype=np.uint8)
    assert set(to_ascii(black, cols=6)) <= {" ", "\n"}
    assert set(to_ascii(white, cols=6)) <= {"@", "\n"}


def test_ascii_invert_swaps_chars():
    white = np.full((10, 10), 255, dtype=np.uint8)
    assert set(to_ascii(white, cols=6, invert=True)) <= {" ", "\n"}


def test_ascii_left_dark_right_bright():
    img = np.zeros((4, 8), dtype=np.uint8)
    img[:, 4:] = 255
    assert to_ascii(img, cols=4) == "  @@"


def test_ascii_accepts_color_image():
    img = np.zeros((10, 10, 3), dtype=np.uint8)
    assert isinstance(to_ascii(img, cols=5), str)


def test_ascii_custom_chars():
    white = np.full((4, 4), 255, dtype=np.uint8)
    assert set(to_ascii(white, cols=4, chars="ab")) <= {"b", "\n"}


def test_ascii_invalid_parameters():
    img = np.zeros((4, 4), dtype=np.uint8)
    with pytest.raises(ValueError):
        to_ascii(img, cols=0)
    with pytest.raises(ValueError):
        to_ascii(img, chars="a")