import os
from collections import deque
from dotenv import load_dotenv
from typing import List, Tuple

load_dotenv()

data = os.getenv("10.1_input")
DIRS = [
    (0, 1),
    (0, -1),
    (1, 0),
    (-1, 0)
]

test_data = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

def get_mazes(data: str) -> List[List[str]]:
    return [block.splitlines() for block in data.strip().split("\n\n")]

def bfs(maze: List[List[str]], start) -> int:
    rows, cols = len(maze), len(maze[0])
    queue = deque([(start[0], start[1], 0)])
    visited = set([start])

    while queue:
        row, col, dist = queue.popleft()
        if maze[row][col] == "S":
            return dist

        for dr, dc in DIRS:
            nr, nc = row + dr, col + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if maze[nr][nc] == "#":
                continue
            if (nr, nc) in visited:
                continue

            visited.add((nr, nc))
            queue.append((nr, nc, dist + 1))
    return None

def solve_part1(data: str) -> int:
    mazes = get_mazes(data)
    res = []
    i = 1
    for maze in mazes:
        distances = []
        for r, row in enumerate(maze):
            for c, cell in enumerate(row):
                if cell == "@":
                    distance = bfs(maze, (r, c))
                    if distance is None:
                        raise ValueError("No shelter found")
                    distances.append(distance)
        print(f"distances {distances} for maze {i}")
        i += 1
        res.append(sum(distances))
    print(res)
    out = 1
    for dist in res:
        out *= dist
    return out

def bfs_part2(maze):
    rows, cols = len(maze), len(maze[0])

    robots = []
    shelters = set()

    for r in range(rows):
        for c in range(cols):

            if maze[r][c] == "@":
                robots.append((r, c))

            elif maze[r][c] == "S":
                shelters.add((r, c))

    start = tuple(robots)

    queue = deque([(start, 0)])
    visited = {start}

    while queue:
        state, dist = queue.popleft()

        # All robots must be in shelters simultaneously
        if all(pos in shelters for pos in state):
            return dist

        for dr, dc in DIRS:
            new_state = []

            for r, c in state:
                nr, nc = r + dr, c + dc

                # Robot cannot move outside the maze
                # or into a wall
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and maze[nr][nc] != "#"
                ):
                    new_state.append((nr, nc))

                else:
                    # Blocked robots remain stationary
                    new_state.append((r, c))

            new_state = tuple(new_state)

            if new_state not in visited:
                visited.add(new_state)
                queue.append((new_state, dist + 1))

    return None

def solve_part2(data):
    mazes = get_mazes(data)

    results = []

    for maze in mazes:
        minimum = bfs_part2(maze)

        if minimum is None:
            raise ValueError("No solution found")

        results.append(minimum)
    print(results)
    out = 1
    for moves in results:
        out *= moves
    return out

if __name__ == "__main__":
    # print(solve_part1(data))
    print(solve_part2(data))

