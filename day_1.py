import os
from dotenv import load_dotenv

load_dotenv()

input = os.getenv("1.1_input")

def get_top_bottom_3(input: str) -> list:
    lines = input.strip().split('\n')
    frequencies = {}
    for line in lines:
        curr = int(line)
        if curr in frequencies:
            frequencies[curr] += 1
        else:
            frequencies[curr] = 1
    sorted_frequencies = sorted(frequencies.items(), key=lambda x: x[1], reverse=True)
    return {"top_3": sorted_frequencies[:3], "bottom_3": sorted_frequencies[-3:]}

def part_one_solution(input: str) -> int:
    candidates = get_top_bottom_3(input)
    top_3 = candidates["top_3"]
    bottom_3 = candidates["bottom_3"]
    res = 1
    for num, _ in top_3:
        res *= num
    print(f"Top 3 numbers: {top_3}, Product: {res}")

    res = 1
    for num, _ in bottom_3:
        res *= num
    print(f"Bottom 3 numbers: {bottom_3}, Product: {res}")

if __name__ == "__main__":
    part_one_solution(input)