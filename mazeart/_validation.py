"""Shared argument checks that raise ``TypeError`` or ``ValueError``."""
from __future__ import annotations

import numpy as np


def check_int(value: object, name: str, minimum: int | None = None) -> None:
    """Raise unless ``value`` is an int (not bool) of at least ``minimum``."""
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise TypeError(f"{name} must be an integer, got {type(value).__name__}")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be at least {minimum}, got {value}")


def check_bool(value: object, name: str) -> None:
    """Raise TypeError unless ``value`` is a bool."""
    if not isinstance(value, (bool, np.bool_)):
        raise TypeError(f"{name} must be a bool, got {type(value).__name__}")


def check_array(value: object, name: str, ndim: tuple[int, ...] | None = None) -> None:
    """Raise unless ``value`` is a non-empty numeric ndarray with allowed ``ndim``."""
    if not isinstance(value, np.ndarray):
        raise TypeError(f"{name} must be a numpy array, got {type(value).__name__}")
    if value.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.issubdtype(value.dtype, np.number) and value.dtype != bool:
        raise TypeError(f"{name} must be numeric, got dtype {value.dtype}")
    if ndim is not None and value.ndim not in ndim:
        raise ValueError(f"{name} must have {' or '.join(map(str, ndim))} dimensions, got {value.ndim}")


def check_sizes(sizes: object, name: str = "sizes") -> None:
    """Raise unless ``sizes`` is a non-empty sequence of positive integers."""
    if isinstance(sizes, (str, bytes)) or not hasattr(sizes, "__iter__"):
        raise TypeError(f"{name} must be a sequence of integers, got {type(sizes).__name__}")
    items = list(sizes)
    if not items:
        raise ValueError(f"{name} must not be empty")
    for item in items:
        check_int(item, f"{name} item", minimum=1)


def check_rows(rows: object, name: str = "rows") -> None:
    """Raise unless ``rows`` is a list of dicts."""
    if not isinstance(rows, list):
        raise TypeError(f"{name} must be a list, got {type(rows).__name__}")
    if not all(isinstance(r, dict) for r in rows):
        raise TypeError(f"{name} must contain only dicts")


def check_seed(seed: object) -> None:
    """Raise TypeError unless ``seed`` is None or an integer."""
    if seed is not None:
        check_int(seed, "seed")
