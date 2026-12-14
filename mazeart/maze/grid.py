from __future__ import annotations
import numpy as np

Cell = tuple[int, int]  # (рядок, стовпець)

# Напрямки: N, E, S, W -> (зсув рядка, зсув стовпця)
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


class Maze:
    """Лабіринт-сітка. Спочатку всі стіни на місці; генератор їх прибирає."""

    def __init__(self, width: int, height: int):
        if width < 1 or height < 1:
            raise ValueError("Ширина й висота лабіринту мають бути не менше 1")
        self.width = width
        self.height = height
        # walls[r, c, d] == True, якщо в клітинці (r, c) є стіна в напрямку d
        self.walls = np.ones((height, width, 4), dtype=bool)
        self.start: Cell = (0, 0)
        self.end: Cell = (height - 1, width - 1)

    def in_bounds(self, cell: Cell) -> bool:
        r, c = cell
        return 0 <= r < self.height and 0 <= c < self.width

    def neighbors(self, cell: Cell) -> list[Cell]:
        """Усі сусідні клітинки в межах сітки (незалежно від стін)."""
        r, c = cell
        result = [(r + dr, c + dc) for dr, dc in DIRECTIONS]
        return [n for n in result if self.in_bounds(n)]

    def open_neighbors(self, cell: Cell) -> list[Cell]:
        """Сусіди, до яких можна пройти (стіни між ними немає). Для розв'язувачів."""
        r, c = cell
        result = []
        for d, (dr, dc) in enumerate(DIRECTIONS):
            n = (r + dr, c + dc)
            if self.in_bounds(n) and not self.walls[r, c, d]:
                result.append(n)
        return result

    def remove_wall(self, a: Cell, b: Cell) -> None:
        """Прибирає стіну між двома сусідніми клітинками (з обох боків)."""
        dr, dc = b[0] - a[0], b[1] - a[1]
        d = DIRECTIONS.index((dr, dc))      # напрямок від a до b
        self.walls[a[0], a[1], d] = False
        self.walls[b[0], b[1], (d + 2) % 4] = False

    def has_wall(self, a: Cell, b: Cell) -> bool:
        dr, dc = b[0] - a[0], b[1] - a[1]
        return bool(self.walls[a[0], a[1], DIRECTIONS.index((dr, dc))])
    def to_array(self) -> np.ndarray:
        """Піксельне представлення: 1 = стіна, 0 = прохід.
        Розмір (2*height+1, 2*width+1); клітинка (r, c) -> піксель (2r+1, 2c+1)."""
        arr = np.ones((2 * self.height + 1, 2 * self.width + 1), dtype=np.uint8)
        for r in range(self.height):
            for c in range(self.width):
                arr[2 * r + 1, 2 * c + 1] = 0
                if not self.walls[r, c, 1]:      # немає східної стіни
                    arr[2 * r + 1, 2 * c + 2] = 0
                if not self.walls[r, c, 2]:      # немає південної стіни
                    arr[2 * r + 2, 2 * c + 1] = 0
        return arr
