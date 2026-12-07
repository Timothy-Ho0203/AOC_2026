import os
from collections import defaultdict, deque
from dotenv import load_dotenv
from functools import cache
from sympy import Matrix

load_dotenv()

d7_input = os.getenv("7.1_input")
AT = "at"
FROM = "from"
BETWEEN = "between"
SHOVEL = "SHOVEL"

test_input = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

def parse_input(input: str) -> dict[str, List[str]]:
    instructions = {}
    lines = input.strip().split("\n")

    for line in lines:
        words = line.split(" ")
        if AT in words:
            coord = words[3].split(",")
            instructions[words[0]] = [AT, coord[0], coord[1]]
        elif FROM in words:
            coord = words[2].split(",")
            instructions[words[0]] = [FROM, coord[0], coord[1], words[-1]]
        else:
            instructions[words[0]] = [BETWEEN, words[3], words[5]]
        
        if "X" in words:
            # Special case where X is never given as the first instruction, but derived from a FROM instruction
            coord = words[2].split(",")
            instructions["X"] = ["from", str(-1 * int(coord[0])), str(-1 * int(coord[1])), words[0]]
    return instructions

def convert_to_int(row: str, col: str) -> Tuple(int, int):
    return (int(row), int(col))

@cache
def solve(target: str, instructions: dict[str, List[str]]) -> Tuple(int, int):
    steps = instructions[target]

    match steps[0]:
        case "at":
            coord = convert_to_int(steps[1], steps[2])
            return convert_to_int(steps[1], steps[2])
        case "from":
            coords = convert_to_int(steps[1], steps[2])
            dest_coords = solve(steps[-1], instructions)
            coord = (coords[0] + dest_coords[0], coords[1] + dest_coords[1])
            return coord
        case "between":
            dest_a = solve(steps[1], instructions)
            dest_b = solve(steps[2], instructions)
            coord = ((dest_a[0] + dest_b[0]) // 2, (dest_a[1] + dest_b[1]) // 2)
            return coord

def parse_as_eqn(input: str):
    equations = []

    for line in input.splitlines():
        line = line.strip()

        if not line:
            continue

        parts = line.split()
        name = parts[0]
        coeffs = defaultdict(int)

        if parts[2] == AT:
            x, y = map(int, parts[3].split(","))
            coeffs[name] = 1
            equations.append((dict(coeffs), (x,y)))
        elif parts[2] == BETWEEN:
            a = parts[3]
            b = parts[5]

            # 2A - B - C = 0
            coeffs[name] += 2
            coeffs[a] -= 1
            coeffs[b] -= 1
            equations.append((dict(coeffs), (0,0)))
        else:
            dx, dy = map(int, parts[2].split(","))
            parent = parts[4]

            # A - B = (dx, dy)
            coeffs[name] += 1
            coeffs[parent] -= 1
            equations.append((dict(coeffs), (dx, dy)))

    return equations

def get_component(equations, target):
    graph = defaultdict(set)

    for coeffs, _ in equations:
        names = [name for name, coefficient in coeffs.items() if coefficient != 0]
        for name in names:
            graph[name].update(names)

    visited = {target}
    queue = deque([target])

    while queue:
        node = queue.popleft()
        for neighbour in graph[node]:
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append(neighbour)
    return visited

def solve_part2(data, target):
    equations = parse_as_eqn(data)
    component = get_component(equations, target)
    # keep only relevant equations
    equations = [(coeffs, coords) for coeffs, coords in equations 
                 if any(coeff != 0 and name in component for name, coeff in coeffs.items())]
    variables = sorted(component)
    index = {
        name: i for i, name in enumerate(variables)
    }

    # construct augmented matrix
    rows = []
    n = len(variables)
    for coeffs, (x, y) in equations:
        row = [0] * (n + 2)
        for name, coefficient in coeffs.items():
            if coefficient != 0:
                row[index[name]] += coefficient
                row[n] = x
                row[n + 1] = y
                rows.append(row)

    reduced, pivots = Matrix(rows).rref()
    # Check consistency
    for i in range(reduced.rows):
        if all(reduced[i, j] == 0 for j in range(n)):
            if (reduced[i, n] != 0 or reduced[i, n + 1] != 0):
                raise ValueError("Contradictory location")

    target_col = index[target]
    if target_col not in pivots:
        raise ValueError(f"{target} cannot be uniquely determined")

    row_idx = pivots.index(target_col) 
    if any(reduced[row_idx, j] != 0 for j in range(n) if j != target_col):
        raise ValueError(f"{target} cannot be uniquely determined")

    x = reduced[row_idx, n]
    y = reduced[row_idx, n + 1]
    return (x, y)

if __name__ == "__main__":
    # instructions = parse_input(d7_input)
    # print(solve("X", instructions))
    print("Part 1: ", solve_part2(d7_input, SHOVEL))
    print("Part 2: ", solve_part2(d7_input, "X"))