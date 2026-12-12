import os
from collections import Counter, deque
from dotenv import load_dotenv
from typing import List, Dict, Tuple

load_dotenv()

grid = os.getenv("9.1_input")
test_grid1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
completed_test_grid1 = """
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
"""

test_grid2 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

SHAPES = {
    "|": {"U", "D"},
    "-": {"L", "R"},
    "F": {"D", "R"},
    "7": {"D", "L"},
    "L": {"U", "R"},
    "J": {"U", "L"}
}

DIRS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1)
}

OPPOSITE = {
    "U": "D",
    "D": "U",
    "L": "R",
    "R": "L"
}

COSTS = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13
}

debug = Counter()

def create_grid(grid: str) -> List[List[str]]:
    lines = grid.strip().split("\n")

    out = []
    for line in lines:
        row = [ch for ch in line]
        out.append(row)
    return out

def possible_shapes(grid: List[List[str]], row: int, col: int) -> List[str]:
    rows, cols = len(grid), len(grid[0])
    possible = []

    for shape, connections in SHAPES.items():
        valid = True
        for dir, (dr, dc) in DIRS.items():
            nr, nc = row + dr, col + dc

            if not (0 <= nr < rows and 0 <= nc < cols):
                if dir in connections:
                    valid = False
                    break
                continue
            neighbour = grid[nr][nc]
            if neighbour == "#":
                if dir in connections:
                    valid = False
                    break
            elif neighbour in SHAPES:
                connects = dir in connections
                neighbour_connects = (OPPOSITE[dir] in SHAPES[neighbour])
                if connects != neighbour_connects:
                    valid = False
                    break
        if valid:
            possible.append(shape)
    return possible

def reconstruct(grid: List[List[str]]) -> List[List[str]]:
    rows, cols = len(grid), len(grid[0])
    queue = deque()
    in_queue = set()

    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == ".":
                queue.append((row, col))
                in_queue.add((row, col))
    while queue:
        row, col = queue.popleft()
        in_queue.remove((row, col))
        if grid[row][col] != ".":
            continue

        possible = possible_shapes(grid, row, col)
        if len(possible) != 1:
            continue

        grid[row][col] = possible[0]
        for dr, dc in DIRS.values():
            nr, nc = row + dr, col + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] != ".":
                continue
            if (nr, nc) not in in_queue:
                queue.append((nr, nc))
                in_queue.add((nr, nc))

    return grid

def calculate_cost(grid:  List[List[str]]) -> int:
    total = 0
    for r_idx, row in enumerate(grid):
        for c_idx, shape in enumerate(row):
            if shape in COSTS:
                total += COSTS[shape] * (1 + r_idx + 1000 * c_idx)
    return total

def solve_part1(data: str) -> int:
    grid = create_grid(data)
    partial_solved = reconstruct(grid)
    for line in partial_solved:
        print(line)
    return calculate_cost(partial_solved)


def solve_part2(data: str) -> int:
    board = create_grid(data)
    if not board or any(len(row) != len(board[0]) for row in board):
        raise ValueError("The board must be a nonempty rectangle")

    positions = [(r, c) for r, row in enumerate(board)
                 for c, tile in enumerate(row) if tile != "#"]
    if not positions:
        raise ValueError("The board has no traces")
    index = {position: i for i, position in enumerate(positions)}
    neighbours = []
    domains = []
    for r, c in positions:
        tile = board[r][c]
        if tile == ".":
            domains.append(set(possible_shapes(board, r, c)))
        elif tile in SHAPES:
            domains.append({tile})
        else:
            raise ValueError(f"Unknown tile {tile!r} at row {r}, column {c}")
        neighbours.append({direction: index.get((r + dr, c + dc))
                           for direction, (dr, dc) in DIRS.items()})

    count = len(positions)

    def propagate(choices):
        """Apply local constraints and prevent a separate loop from closing."""
        while True:
            queue = deque(range(count))
            while queue:
                i = queue.popleft()
                valid = set()
                for shape in choices[i]:
                    if all(
                        (direction not in SHAPES[shape] if neighbour is None else
                         any((direction in SHAPES[shape]) ==
                             (OPPOSITE[direction] in SHAPES[other])
                             for other in choices[neighbour]))
                        for direction, neighbour in neighbours[i].items()
                    ):
                        valid.add(shape)
                if not valid:
                    return False
                if valid != choices[i]:
                    choices[i] = valid
                    queue.extend(neighbour for neighbour in neighbours[i].values()
                                 if neighbour is not None)

            parent = list(range(count))
            size = [1] * count

            def root(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i

            # Edges present in every candidate shape form paths or closed loops.
            for i in range(count):
                for direction in ("D", "R"):
                    j = neighbours[i][direction]
                    if j is None or not all(direction in SHAPES[s] for s in choices[i]):
                        continue
                    a, b = root(i), root(j)
                    if a == b:
                        if size[a] != count:
                            return False
                    else:
                        parent[b] = a
                        size[a] += size[b]

            # Connecting the ends of a fixed path would close it too early.
            changed = False
            for i in range(count):
                valid = set(choices[i])
                for direction, j in neighbours[i].items():
                    if (j is not None and root(i) == root(j) and
                            size[root(i)] < count and
                            not all(direction in SHAPES[s] for s in choices[i])):
                        valid = {s for s in valid if direction not in SHAPES[s]}
                if not valid:
                    return False
                if valid != choices[i]:
                    choices[i] = valid
                    changed = True
            if changed:
                continue

            # Even an unfinished loop must still be able to reach every tile.
            reached = {0}
            pending = [0]
            while pending:
                i = pending.pop()
                for direction, j in neighbours[i].items():
                    if (j is not None and j not in reached and
                            any(direction in SHAPES[s] for s in choices[i]) and
                            any(OPPOSITE[direction] in SHAPES[s] for s in choices[j])):
                        reached.add(j)
                        pending.append(j)
            return len(reached) == count

    def one_loop(choices):
        seen = set()
        previous = None
        current = 0
        while current not in seen:
            seen.add(current)
            shape = next(iter(choices[current]))
            exits = []
            for direction in SHAPES[shape]:
                j = neighbours[current][direction]
                if (j is None or OPPOSITE[direction] not in
                        SHAPES[next(iter(choices[j]))]):
                    return False
                exits.append(j)
            next_tile = exits[0] if exits[0] != previous else exits[1]
            previous, current = current, next_tile
        return current == 0 and len(seen) == count

    def search(choices):
        pending = [choices]
        while pending:
            candidate = pending.pop()
            if not propagate(candidate):
                continue
            unresolved = [i for i, domain in enumerate(candidate) if len(domain) > 1]
            if not unresolved:
                if one_loop(candidate):
                    return candidate
                continue

            i = min(unresolved, key=lambda j: len(candidate[j]))
            for shape in reversed(tuple(SHAPES)):
                if shape in candidate[i]:
                    branch = [domain.copy() for domain in candidate]
                    branch[i] = {shape}
                    pending.append(branch)
        return None

    solution = search(domains)
    if solution is None:
        raise ValueError("No single-loop completion exists for this board")
    for (r, c), domain in zip(positions, solution):
        board[r][c] = next(iter(domain))
    return calculate_cost(board)

if __name__ == "__main__":
    # print(solve_part1(grid))
    # grid = reconstruct_full_grid(test_grid1)
    # for line in grid:
    #     print(line)
    # print(calculate_cost(grid))
    # validate_example(completed_test_grid1)
    print(solve_part2(grid))
