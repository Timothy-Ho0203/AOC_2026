import os
from dotenv import load_dotenv

load_dotenv()

input = os.getenv("4.1_input")

def normalise_input(input: str) -> list[list[str]]:
    lines = input.strip().split('\n')
    return [[ch for ch in line.strip()] for line in lines]

def normalise_input_part2(input: str) -> list[str]:
    lines = input.strip().split('\n')
    return [ch for ch in "".join(lines).strip()]

def min_cost(barcode: list[str]) -> int:
    n = len(barcode)

    for k in range(1, n + 1):
        instructions = [None] * k
        valid = True

        for idx, char in enumerate(barcode):
            if char == "?":
                continue
            instruction_idx = idx % k
            if instructions[instruction_idx] is None:
                instructions[instruction_idx] = char
            elif instructions[instruction_idx] != char:
                valid = False
                break
        if valid:
            return k

if __name__ == "__main__":
    barcodes = normalise_input(input)
    print(f"Minimum cost: {sum(min_cost(barcode) for barcode in barcodes)}")
    print(f"Minimum cost part 2: {min_cost(normalise_input_part2(input))}")