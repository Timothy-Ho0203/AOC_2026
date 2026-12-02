import os
from collections import Counter
from dotenv import load_dotenv

load_dotenv()

RED = "r"
ORANGE = "o"
YELLOW = "y"
GREEN = "g"
BLUE = "b"
VIOLET = "v"

ADJ_MATRIX = {
    RED: {ORANGE: 1, YELLOW: 2, GREEN: 3, BLUE: 4, VIOLET: 5, RED: 6},
    ORANGE: {YELLOW: 1, GREEN: 2, BLUE: 3, VIOLET: 4, RED: 5, ORANGE: 6},
    YELLOW: {GREEN: 1, BLUE: 2, VIOLET: 3, RED: 4, ORANGE: 5, YELLOW: 6},
    GREEN: {BLUE: 1, VIOLET: 2, RED: 3, ORANGE: 4, YELLOW: 5, GREEN: 6},
    BLUE: {VIOLET: 1, RED: 2, ORANGE: 3, YELLOW: 4, GREEN: 5, BLUE: 6},
    VIOLET: {RED: 1, ORANGE: 2, YELLOW: 3, GREEN: 4, BLUE: 5, VIOLET: 6}
}

def calc_dist(program: str) -> int:
    dist = 0
    curr = RED
    for dest in program:
        dist += ADJ_MATRIX[curr][dest]
        curr = dest
    return dist

def rearrange_program(program: str) -> str:
    freq = Counter(program)
    available_waypoints = list(freq.keys())
    res = ""
    curr = RED
    while available_waypoints:
        order = list(ADJ_MATRIX[curr].keys())
        available_waypoints.sort(key=order.index)
        res += freq[available_waypoints[-1]] * available_waypoints[-1]
        curr = available_waypoints[-1]
        available_waypoints.pop()
    
    return res
    

if __name__ == "__main__":
    input = os.getenv("2.1_input")
    print(f"Original dist: {calc_dist(input)}")
    rearranged = rearrange_program(input)
    print(rearranged)
    print(f"Rearranged program dist: {calc_dist(rearranged)}")
