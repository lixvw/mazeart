"""Grid representation of a rectangular maze."""
from __future__ import annotations

import numpy as np

Cell = tuple[int, int]

# Directions in the order north, east, south, west as (row offset, column offset).
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]

MIN_SIZE = 1


def _is_int(value: object) -> bool:
    """Return True for real integers (booleans are rejected)."""
    return isinstance(value, (int, np.integer)) and not isinstance(value, bool)


def _is_cell(cell: object) -> bool:
    """Return True if ``cell`` is a pair of integers."""
    return (
        isinstance(cell, (tuple, list))
        and len(cell) == 2
        and all(_is_int(v) for v in cell)
    )


class Maze:
    """A rectangular maze stored as a grid of cells with walls.

    All walls are present when the maze is created, and a generator removes
    walls to carve passages. A cell is a ``(row, column)`` tuple.

    Attributes:
        width: Number of columns of cells.
        height: Number of rows of cells.
        walls: Boolean array of shape ``(height, width, 4)``. ``walls[r, c, d]``
            is True if cell ``(r, c)`` has a wall in direction ``d``
            (0 north, 1 east, 2 south, 3 west).
        start: Start cell, ``(0, 0)``.
        end: Finish cell, ``(height - 1, width - 1)``.

    Example:
        >>> maze = Maze(3, 2)
        >>> maze.width, maze.height
        (3, 2)
        >>> maze.start, maze.end
        ((0, 0), (1, 2))
    """

    def __init__(self, width: int, height: int) -> None:
        """Create a maze with all walls in place.

        Args:
            width: Number of columns, an integer of at least 1.
            height: Number of rows, an integer of at least 1.

        Raises:
            TypeError: If ``width`` or ``height`` is not an integer.
            ValueError: If ``width`` or ``height`` is smaller than 1.

        Example:
            >>> Maze(4, 3).walls.shape
            (3, 4, 4)
        """
        if not (_is_int(width) and _is_int(height)):
            raise TypeError("width and height must be integers")
        if width < MIN_SIZE or height < MIN_SIZE:
            raise ValueError(f"width and height must be at least {MIN_SIZE}")
        self.width = int(width)
        self.height = int(height)
        self.walls = np.ones((self.height, self.width, 4), dtype=bool)
        self.start: Cell = (0, 0)
        self.end: Cell = (self.height - 1, self.width - 1)

    def _check_cell(self, cell: object, name: str = "cell") -> Cell:
        """Validate a cell and return it as a tuple of Python integers."""
        if not _is_cell(cell):
            raise TypeError(f"{name} must be a (row, column) pair of integers")
        row, col = int(cell[0]), int(cell[1])
        if not (0 <= row < self.height and 0 <= col < self.width):
            raise ValueError(f"{name} {(row, col)} is outside the maze")
        return row, col

    def _direction(self, a: Cell, b: Cell) -> tuple[Cell, Cell, int]:
        """Validate two cells and return them with the direction from a to b."""
        a = self._check_cell(a, "a")
        b = self._check_cell(b, "b")
        try:
            return a, b, DIRECTIONS.index((b[0] - a[0], b[1] - a[1]))
        except ValueError:
            raise ValueError(f"cells {a} and {b} are not adjacent") from None

    def in_bounds(self, cell: Cell) -> bool:
        """Check whether a cell lies inside the maze.

        Args:
            cell: A ``(row, column)`` pair of integers.

        Returns:
            True if the cell is inside the grid, otherwise False.

        Raises:
            TypeError: If ``cell`` is not a pair of integers.

        Example:
            >>> maze = Maze(3, 3)
            >>> maze.in_bounds((2, 2)), maze.in_bounds((3, 0))
            (True, False)
        """
        if not _is_cell(cell):
            raise TypeError("cell must be a (row, column) pair of integers")
        return 0 <= cell[0] < self.height and 0 <= cell[1] < self.width

    def neighbors(self, cell: Cell) -> list[Cell]:
        """Return all neighbouring cells inside the grid, ignoring walls.

        Args:
            cell: A ``(row, column)`` pair inside the maze.

        Returns:
            Neighbours in the order north, east, south, west.

        Raises:
            TypeError: If ``cell`` is not a pair of integers.
            ValueError: If ``cell`` is outside the maze.

        Example:
            >>> Maze(3, 3).neighbors((0, 0))
            [(0, 1), (1, 0)]
        """
        r, c = self._check_cell(cell)
        result = [(r + dr, c + dc) for dr, dc in DIRECTIONS]
        return [
            n for n in result
            if 0 <= n[0] < self.height and 0 <= n[1] < self.width
        ]

    def open_neighbors(self, cell: Cell) -> list[Cell]:
        """Return the neighbours that can be reached without crossing a wall.

        Args:
            cell: A ``(row, column)`` pair inside the maze.

        Returns:
            Reachable neighbours in the order north, east, south, west.

        Raises:
            TypeError: If ``cell`` is not a pair of integers.
            ValueError: If ``cell`` is outside the maze.

        Example:
            >>> maze = Maze(2, 2)
            >>> maze.open_neighbors((0, 0))
            []
            >>> maze.remove_wall((0, 0), (0, 1))
            >>> maze.open_neighbors((0, 0))
            [(0, 1)]
        """
        r, c = self._check_cell(cell)
        result = []
        for d, (dr, dc) in enumerate(DIRECTIONS):
            n = (r + dr, c + dc)
            inside = 0 <= n[0] < self.height and 0 <= n[1] < self.width
            if inside and not self.walls[r, c, d]:
                result.append(n)
        return result

    def remove_wall(self, a: Cell, b: Cell) -> None:
        """Remove the wall between two adjacent cells (on both sides).

        Args:
            a: First cell.
            b: Second cell, adjacent to ``a``.

        Raises:
            TypeError: If a cell is not a pair of integers.
            ValueError: If a cell is outside the maze or the cells are not adjacent.

        Example:
            >>> maze = Maze(2, 2)
            >>> maze.remove_wall((0, 0), (1, 0))
            >>> maze.has_wall((0, 0), (1, 0))
            False
        """
        a, b, d = self._direction(a, b)
        self.walls[a[0], a[1], d] = False
        self.walls[b[0], b[1], (d + 2) % 4] = False

    def has_wall(self, a: Cell, b: Cell) -> bool:
        """Check whether there is a wall between two adjacent cells.

        Args:
            a: First cell.
            b: Second cell, adjacent to ``a``.

        Returns:
            True if the wall is present.

        Raises:
            TypeError: If a cell is not a pair of integers.
            ValueError: If a cell is outside the maze or the cells are not adjacent.

        Example:
            >>> Maze(2, 2).has_wall((0, 0), (0, 1))
            True
        """
        a, b, d = self._direction(a, b)
        return bool(self.walls[a[0], a[1], d])

    def to_array(self) -> np.ndarray:
        """Convert the maze to a pixel array.

        Cell ``(r, c)`` is the pixel ``(2r + 1, 2c + 1)`` and a passage between
        two neighbouring cells is the pixel between them.

        Returns:
            A ``uint8`` array of shape ``(2 * height + 1, 2 * width + 1)``
            where 1 is a wall and 0 is a passage.

        Example:
            >>> maze = Maze(2, 2)
            >>> maze.to_array().shape
            (5, 5)
        """
        arr = np.ones((2 * self.height + 1, 2 * self.width + 1), dtype=np.uint8)
        for r in range(self.height):
            for c in range(self.width):
                arr[2 * r + 1, 2 * c + 1] = 0
                if not self.walls[r, c, 1]:      # no east wall
                    arr[2 * r + 1, 2 * c + 2] = 0
                if not self.walls[r, c, 2]:      # no south wall
                    arr[2 * r + 2, 2 * c + 1] = 0
        return arr
