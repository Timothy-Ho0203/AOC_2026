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

def initialise_domains(grid: List[List[str]]):
    domains = {}
    for r, row in enumerate(grid):
        for c, char in enumerate(row):
            if char == "#":
                continue
            if char == ".":
                domains[(r, c)] = set(SHAPES)
            else:
                domains[(r, c)] = {char}
    return domains

def propagate(domains):
    queue = deque(domains)
    in_queue = set(queue)
    while queue:
        r, c = queue.popleft()
        in_queue.remove((r, c))
        old_domain = domains[(r, c)]
        new_domain = set()

        for shape in old_domain:
            valid = True
            for direction, (dr, dc) in DIRS.items():
                nr, nc = r + dr, c + dc
                neighbour = (nr, nc)
                connects = direction in SHAPES[shape]

                if neighbour not in domains:
                    if connects:
                        valid = False
                        break
                    continue

                opposite = OPPOSITE[direction]
                compatible = any(connects == (opposite in SHAPES[neighbour_shape]) for neighbour_shape in domains[neighbour])
                if not compatible:
                    valid = False
                    break
            if valid:
                new_domain.add(shape)
        if not new_domain:
            return False
        if new_domain == old_domain:
            continue

        domains[(r, c)] = new_domain

        for dr, dc in DIRS.values():
            neighbour = (r + dr, c + dc)
            if neighbour in domains and neighbour not in in_queue:
                queue.append(neighbour)
                in_queue.add(neighbour)
    return True

def confirmed_neighbours(cell, domains):
    r, c = cell

    for direction, (dc, dr) in DIRS.items():
        neighbour = (r + dr, c + dc)
        if neighbour not in domains:
            continue

        opposite = OPPOSITE[direction]
        connects_here = all(direction in SHAPES[shape] for shape in domains[cell])
        connects_there = all(opposite in SHAPES[shape] for shape in domains[neighbour])
        if connects_here and connects_there:
            yield neighbour

def has_premature_cycle(domains):
    visited = set()
    total = len(domains)

    for start in domains:
        if start in visited:
            continue
        stack = [start]
        component = set()

        while stack:
            cell = stack.pop()
            if cell in component:
                continue
        component.add(cell)
        visited.add(cell)

        for neighbour in confirmed_neighbours(cell, domains):
            if neighbour not in component:
                stack.append(neighbour)
    closed = all(sum(1 for _ in confirmed_neighbours(cell, domains)) == 2 for cell in component)
    if closed and len(component) < total:
        return True

    return False

def is_single_loop(domains):
    if not domains:
        return False

    start = next(iter(domains))
    visited = set()
    stack = [start]
    while stack:
        cell = stack.pop()
        if cell in visited:
            continue
        visited.add(cell)

        for neighbour in confirmed_neighbours(cell, domains):
            if neighbour not in visited:
                stack.append(neighbour)
    return len(visited) == len(domains)

def solve_part2(domains):
    debug["calls"] += 1
    if not propagate(domains):
        debug["prop fail"] += 1
        return None
    if has_premature_cycle(domains):
        debug["premature cycle"] += 1
        return None
    if all(len(domain) == 1 for domain in domains.values()):
        if is_single_loop(domains):
            debug["solutions"] += 1
            return domains
        debug["disconnected"] += 1
        return None
    cell = min((cell for cell in domains if len(domains[cell]) > 1), key=lambda cell: len(domains[cell]))
    for shape in sorted(domains[cell]):
        new_domains = {
            pos: values.copy() for pos, values in domains.items()
        }
        new_domains[cell] = {shape}
        result = solve_part2(new_domains)
        if result is not None:
            return result
    return None

def reconstruct_full_grid(data):
    grid = create_grid(data)
    domains = initialise_domains(grid)
    print(f"initial domains {len(domains)}")
    print(f"propagation successful: {propagate(domains)}")
    print("remaining unsolved: ", sum(len(domain) > 1 for domain in domains.values()))
    solution = solve_part2(domains)
    print(debug)
    if solution is None:
        raise ValueError("no valid reconstruction")
    result = [list(row) for row in grid]

    for (r, c), domain in solution.items():
        result[r][c] = next(iter(domain))
    return ["".join(row) for row in result]

def validate_example(data):
    grid = create_grid(data)
    domains = initialise_domains(grid)
    print("total trace cells ", len(domains))
    print("propagation ", propagate(domains))
    print("premature cycle ", has_premature_cycle(domains))
    print("single loop ", is_single_loop(domains))

def test_solution_path(damaged, completed):
    domains = initialise_domains(damaged)

    for r, row in enumerate(completed):
        for c, shape in enumerate(row):
            if shape == "#":
                continue
            if shape not in domains[(r,c)]:
                print("incompatible shape ", (r, c), shape)
                return

            domains[(r, c)] = {shape}
    print("propagation ", propagate(domains))
    print("premature cycle ", has_premature_cycle(domains))
    print("single loop ", is_single_loop(domains))
    print("unresolved:", sum(len(domain)>1 for domain in domains.values()))
    print("damaged dim", len(damaged), len(damaged[0]))
    print("completed dim", len(completed), len(completed[0]))


if __name__ == "__main__":
    # print(solve_part1(grid))
    # grid = reconstruct_full_grid(test_grid1)
    # for line in grid:
    #     print(line)
    # print(calculate_cost(grid))
    # validate_example(completed_test_grid1)
    cg = create_grid(completed_test_grid1)
    tg = create_grid(test_grid1)
    test_solution_path(tg, cg)
    