import os
from dotenv import load_dotenv

load_dotenv()

input = os.getenv("3.1_input")

test_5 = """
#.#.#
.....
#.#.#
.....
#.#.#
"""

test_30 = """
#####
#####
#####
#####
#####
"""

def normalise_input(input: str) -> list[list[str]]:
    lines = input.strip().split('\n')
    return [[ch for ch in line.strip()] for line in lines]

# Returns a list of corners and the distances to other corners in the same row ((x,y), [distances])
def get_square_corners(grid: list[list[str]]) -> list[list[tuple[tuple[int, int], list[int]]]]:
    starting_corners: list[list[tuple[tuple[int, int], list[int]]]] = []
    rows = len(grid)
    cols = len(grid[0])
    for i in range(rows):
        seen_corners: list[tuple[tuple[int, int], list[int]]] = []
        for j in range(cols):
            if grid[i][j] == '#':
                for corner in seen_corners:
                    corner[1].append(j - corner[0][1])
                seen_corners.append(((i, j), []))
        starting_corners.append(seen_corners)
    return starting_corners

def count_horizontal_squares(input: str) -> int:
    grid = normalise_input(input)
    rows = len(grid)
    cols = len(grid[0])
    corners_map = get_square_corners(grid)
    count = 0

    for corners in corners_map:
        for corner, distances in corners:
            for dist in distances:
                if corner[1] + dist >= cols or corner[0] + dist >= rows:
                    continue
                if grid[corner[0] + dist][corner[1]] == '#' and grid[corner[0] + dist][corner[1] + dist] == '#':
                    count += 1

    return count

def count_rotated_squares(input: str) -> int:
    grid = normalise_input(input)
    points = [
        (row, col)
        for row, line in enumerate(grid)
        for col, cell in enumerate(line)
        if cell == '#'
    ]
    point_set = set(points)
    squares: set[frozenset[tuple[int, int]]] = set()

    for i, (row1, col1) in enumerate(points):
        for j in range(i + 1, len(points)):
            row2, col2 = points[j]
            row_offset = row2 - row1
            col_offset = col2 - col1

            for rotated_row, rotated_col in (
                (-col_offset, row_offset),
                (col_offset, -row_offset),
            ):
                third = (row1 + rotated_row, col1 + rotated_col)
                fourth = (row2 + rotated_row, col2 + rotated_col)
                if third in point_set and fourth in point_set:
                    squares.add(frozenset(((row1, col1), (row2, col2), third, fourth)))

    return len(squares)
        
if __name__ == "__main__":
    print(count_horizontal_squares(input))
    print(count_rotated_squares(input))
