import os
from array import array
from collections import deque
from heapq import heappop, heappush
from itertools import combinations
from dotenv import load_dotenv
from typing import List, NamedTuple, Tuple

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

class _RobotArea(NamedTuple):
    start: int
    shelter: int
    moves: List[List[int]]
    predecessors: List[List[List[int]]]
    size: int


def _robot_areas(maze: List[str]) -> List[_RobotArea]:
    if not maze or any(len(row) != len(maze[0]) for row in maze):
        raise ValueError("Region must be a nonempty rectangle")

    unseen = {(r, c) for r, row in enumerate(maze)
              for c, tile in enumerate(row) if tile != "#"}
    areas = []
    while unseen:
        component = {unseen.pop()}
        pending = list(component)
        while pending:
            r, c = pending.pop()
            for dr, dc in DIRS:
                neighbour = (r + dr, c + dc)
                if neighbour in unseen:
                    unseen.remove(neighbour)
                    component.add(neighbour)
                    pending.append(neighbour)

        cells = sorted(component)
        starts = [i for i, (r, c) in enumerate(cells) if maze[r][c] == "@"]
        shelters = [i for i, (r, c) in enumerate(cells) if maze[r][c] == "S"]
        if len(starts) != 1 or len(shelters) != 1:
            raise ValueError("Each disconnected area needs one robot and one shelter")

        cell_index = {cell: i for i, cell in enumerate(cells)}
        moves = [[cell_index.get((r + dr, c + dc), i)
                  for i, (r, c) in enumerate(cells)] for dr, dc in DIRS]
        predecessors = [[[] for _ in cells] for _ in DIRS]
        for direction, destinations in enumerate(moves):
            for current, destination in enumerate(destinations):
                predecessors[direction][destination].append(current)
        areas.append(_RobotArea(starts[0], shelters[0], moves,
                                predecessors, len(cells)))
    return areas


def _pair_distances(first: _RobotArea, second: _RobotArea) -> array:
    """Exact broadcast distances to the two shelters for every position pair."""
    width = second.size
    distances = array("i", [-1]) * (first.size * width)
    goal = first.shelter * width + second.shelter
    distances[goal] = 0
    queue = deque([goal])

    while queue:
        state = queue.popleft()
        first_pos, second_pos = divmod(state, width)
        next_distance = distances[state] + 1
        for direction in range(len(DIRS)):
            for previous_first in first.predecessors[direction][first_pos]:
                offset = previous_first * width
                for previous_second in second.predecessors[direction][second_pos]:
                    previous_state = offset + previous_second
                    if distances[previous_state] == -1:
                        distances[previous_state] = next_distance
                        queue.append(previous_state)
    return distances


def astar_part2(maze: List[str]) -> int | None:
    areas = _robot_areas(maze)
    if not areas:
        raise ValueError("Region has no robots")

    pairs = [(i, j, areas[j].size, _pair_distances(areas[i], areas[j]))
             for i, j in combinations(range(len(areas)), 2)]
    start = tuple(area.start for area in areas)
    goal = tuple(area.shelter for area in areas)

    def lower_bound(state: Tuple[int, ...]) -> int:
        bound = 0
        for i, j, width, distances in pairs:
            distance = distances[state[i] * width + state[j]]
            if distance == -1:
                return -1
            bound = max(bound, distance)
        return bound

    initial_bound = lower_bound(start)
    if initial_bound == -1:
        return None
    if len(areas) == 2:
        return initial_bound  # The pair table is exact for the whole region.

    frontier = [(initial_bound, 0, start)]
    best_distance = {start: 0}
    while frontier:
        _, distance, state = heappop(frontier)
        if distance != best_distance[state]:
            continue
        if state == goal:
            return distance

        for direction in range(len(DIRS)):
            next_state = tuple(area.moves[direction][position]
                               for area, position in zip(areas, state))
            next_distance = distance + 1
            if next_state == state or next_distance >= best_distance.get(next_state, float("inf")):
                continue
            bound = lower_bound(next_state)
            if bound == -1:
                continue
            best_distance[next_state] = next_distance
            heappush(frontier, (next_distance + bound, next_distance, next_state))
    return None

def solve_part2(data):
    mazes = get_mazes(data)

    results = []

    for maze in mazes:
        minimum = astar_part2(maze)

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

