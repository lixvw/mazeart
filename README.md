# MazeArt

Бібліотека на Python для **генерації, розв'язування та візуалізації лабіринтів**.
Є три алгоритми генерації (DFS, Prim, Kruskal), три алгоритми розв'язування
(BFS, A*, Dijkstra), малювання в PNG, постери та GIF-анімації.

![Постер](docs/images/poster.png)

## Можливості

- Генерація лабіринту: `dfs`, `prim`, `kruskal` (з `seed` для відтворюваності).
- Розв'язування: `bfs`, `astar`, `dijkstra` (довжина шляху, відвідані клітинки, час).
- Малювання лабіринту та шляху з кольоровим градієнтом у PNG.
- Постер із заголовком і статистикою.
- GIF-анімація створення лабіринту та його розв'язування.
- Командний рядок `mazeart`.

## Встановлення (Windows, PowerShell)

```powershell
git clone https://github.com/lixvw/mazeart.git
cd mazeart
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

Якщо PowerShell забороняє запуск скриптів, один раз виконайте:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Використання з командного рядка

Створити лабіринт і GIF його створення:

```powershell
mazeart generate --width 25 --height 25 --algorithm dfs --seed 1 --output out/maze.png --gif out/generation.gif
```

Розв'язати лабіринт, зберегти шлях, постер і GIF:

```powershell
mazeart solve --width 25 --height 25 --algorithm dfs --seed 1 --solver astar --output out/solved.png --poster out/poster.png --gif out/solve.gif
```

Команда `solve` сама будує лабіринт за тими самими `--width`, `--height`,
`--algorithm` і `--seed`: однакові параметри дають однаковий лабіринт.
Усі параметри: `mazeart --help`, `mazeart solve --help`.

| Параметр | Значення за замовчуванням | Що робить |
|---|---|---|
| `--width`, `--height` | 25 | розмір у клітинках (мінімум 2) |
| `--algorithm` | dfs | алгоритм генерації: dfs, prim, kruskal |
| `--solver` | astar | алгоритм розв'язування: bfs, astar, dijkstra |
| `--seed` | випадково | число для відтворюваності |
| `--scale` | 12 | розмір однієї точки в пікселях |
| `--output` | out/maze.png, out/solved.png | куди зберегти PNG |
| `--poster` | немає | зберегти постер зі статистикою |
| `--gif` | немає | зберегти GIF-анімацію |

## Використання в Python

```python
from mazeart.maze import Maze, generate_dfs, solve_astar
from mazeart.art.render import render_poster

maze = Maze(25, 25)
generate_dfs(maze, seed=1)       # прибирає стіни, повертає список кроків
result = solve_astar(maze)       # шлях, відвідані клітинки, кроки, час
render_poster(maze, result, algorithm="A*", filename="out/poster.png")
```

## Приклади

Лабіринт і розв'язок (шлях змінює колір від старту до фінішу):

| Лабіринт | Розв'язок |
|---|---|
| ![Лабіринт](docs/images/maze.png) | ![Розв'язок](docs/images/solved.png) |

Створення лабіринту:

![Генерація](docs/images/generation.gif)

Розв'язування: спочатку заливаються відвідані клітинки, потім малюється шлях:

![Розв'язування](docs/images/solve.gif)

## Порівняння алгоритмів

Порівняння зроблено модулем `mazeart.maze.benchmark` (кожен замір виконано
один раз, `seed=1`). Графіки будує `python -m mazeart.art.charts`.

![Генератори](docs/images/benchmark_generators.png)

![Розв'язувачі](docs/images/benchmark_solvers.png)

Лабіринт 100×100:

| Генератор | Час, с | Глухих кутів |
|---|---|---|
| DFS | 0.0393 | 1012 |
| Prim | 0.0657 | 3084 |
| Kruskal | 0.0539 | 3089 |

Розв'язування лабіринту 100×100, створеного Kruskal:

| Розв'язувач | Відвідано клітинок | Час, с |
|---|---|---|
| BFS | 8707 | 0.0139 |
| A* | 4842 | 0.0120 |
| Dijkstra | 8717 | 0.0202 |

Висновки:

- DFS дає довгі звивисті коридори: глухих кутів утричі менше, ніж у Prim і
  Kruskal, а шлях від старту до фінішу найдовший (2241 клітинка проти 411 і 307).
- A* відвідує помітно менше клітинок, ніж BFS і Dijkstra: у лабіринті Kruskal
  майже вдвічі менше. У DFS-лабіринті виграш майже непомітний (4526 проти 4621),
  бо там мало розгалужень.
- BFS і Dijkstra відвідують майже однакову кількість клітинок, бо всі кроки
  мають однакову вартість. Dijkstra повільніший, ймовірно через додаткові
  витрати на чергу з пріоритетами.
- - Час одного запуску залежить від комп'ютера й змінюється від запуску до
  запуску (кожен замір виконано один раз), тому таблиці й графіки можуть
  трохи відрізнятися за часом. Кількість відвіданих клітинок і глухих кутів
  при тому самому `seed` завжди однакова, тож порівнювати алгоритми надійніше
  саме за цими числами.
  
## Як це працює

`maze.to_array()` повертає масив розміром `(2*height+1, 2*width+1)`, де
`1` це стіна, а `0` прохід. Клітинка `(r, c)` лежить у пікселі `(2r+1, 2c+1)`,
а між двома сусідніми клітинками є піксель-«міст». Усі функції малювання
працюють саме з цим масивом.

## Структура проєкту

```
mazeart/
  maze/        сітка, генератори, розв'язувачі, benchmark
  art/
    render.py      PNG, шлях градієнтом, постер
    animate.py     GIF створення лабіринту
    solve_anim.py  GIF розв'язування
  cli.py       командний рядок
tests/         тести pytest
docs/images/   картинки для README
```

## Тести

```powershell
pytest -v
```

## Бібліотеки

numpy, Pillow, matplotlib, pytest.