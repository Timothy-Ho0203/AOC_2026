import os
from collections import defaultdict, deque
from dotenv import load_dotenv
from math import isqrt

load_dotenv()

d6_input = os.getenv("6.1_input")
TARGET = int(os.getenv("6.2_target"))
TEST_TARGET = 7
test_input = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
known = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35)
}
test_known = {
    1: (11, 20),
    2: (10, 22),
    3: (12, 20)
}

def create_adj_matrix(input: str) -> dict[int, set[int]]:
    adj_matrix = defaultdict(set)
    lines = input.strip().split('\n')
    for line in lines:
        curr, adj_nodes = line.split("-")
        curr = int(curr)
        for node in adj_nodes.split(","):
            node = int(node)
            adj_matrix[curr].add(node)
            adj_matrix[node].add(curr)
    return adj_matrix

def get_middle_id(input: str) -> str:
    adj_matrix = create_adj_matrix(input)
    total_nodes = len(adj_matrix)
    corner_nodes = [node for node, adj_nodes in adj_matrix.items() if len(adj_nodes) == 2]
    max_dist_from_corner = defaultdict(int)
    for node in corner_nodes:
        queue = deque([(node, 0)])
        visited = set()

        while queue:
            curr, dist = queue.popleft()
            if curr in visited:
                continue
            visited.add(curr)
            max_dist_from_corner[curr] = max(max_dist_from_corner[curr], dist)

            for adj_node in adj_matrix[curr]:
                if adj_node not in visited:
                    queue.append((adj_node, dist + 1))
    
    res_dist = float('inf')
    res = 0
    for node, dist in max_dist_from_corner.items():
        if dist < res_dist:
            res = node
            res_dist = dist
    
    return res

def bfs(graph: dict[int, set[int]], start: int) -> Dict(int, int):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        curr = queue.popleft()
        for neighbour in graph[curr]:
            if neighbour not in distances:
                distances[neighbour] = distances[curr] + 1
                queue.append(neighbour)
    return distances

def reconstruct_coordinates(graph: dict[int, set[int]]) -> dict[int, Tuple(int, int)]:
    n = isqrt(len(graph))
    corners = [node for node in graph if len(graph[node]) == 2]
    corner1 = corners[0]
    dist_c1 = bfs(graph, corner1)

    corner2 = next(corner for corner in corners if dist_c1[corner] == n - 1)
    dist_c2 = bfs(graph, corner2)

    coords = {}

    for node in graph:
        to_corner1 = dist_c1[node]
        to_corner2 = dist_c2[node]

        row = (to_corner1 + to_corner2 - (n - 1)) // 2
        col = (to_corner1 - to_corner2 + (n - 1)) // 2
        coords[node] = (row, col)
    return coords

def orientations(row: int, col: int) -> List[Tuple(int)]:
    return [
        (row, col),
        (row, -col),
        (-row, col),
        (-row, -col),
        (col, row),
        (col, -row),
        (-col, row),
        (-col, -row)
    ]

def get_coordinates(graph: dict[int, set[int]], target: int, known: dict(int, Tuple(int, int))) -> Tuple(int, int):
    coords = reconstruct_coordinates(graph)

    r1, c1 = coords[1]

    for i, (tr1, tc1) in enumerate(orientations(r1, c1)):
        # Arbitrarily set first coordinate to define offset, can be chosen on any of given coordinates
        offset_r = known[1][0] - tr1
        offset_c = known[1][1] - tc1
        valid = True

        for node, (expected_r,expected_c) in known.items():
            r, c = coords[node]
            tr, tc = orientations(r,c)[i]

            if (tr + offset_r, tc + offset_c) != (expected_r, expected_c):
                valid = False
                break
        
        if valid:
            r, c = coords[target]
            tr, tc = orientations(r, c)[i]
            return (tr + offset_r, tc + offset_c)
    raise ValueError("No valid transformation")

def solve_p2(input: str) -> Tuple(int, int):
    adj_matrix = create_adj_matrix(input)
    return get_coordinates(adj_matrix, TARGET, known)


if __name__ == "__main__":
    print(f"Center id: {get_middle_id(d6_input)}")
    print(f"coordinate: {solve_p2(d6_input)}")