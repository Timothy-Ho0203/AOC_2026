import os
from collections import deque
from dotenv import load_dotenv

load_dotenv()

input = os.getenv("5.1_input")
test_input = "[9] [*9] [/2] [1->9] [oct] [bksp]"
BACK = "bksp"
OCT = "oct"
DIV = "divide"
MULTIPLY = "multiply"
DIGIT = "digit"
SWAP = "swap"
MAX_OPS = 3
MAX_DIGITS = 10 ** 4

def normalise_input(input: str) -> list[str]:
    lines = input.strip().split(' ')
    return [line.strip()[1:-1] for line in lines]

def check_button_type(button: str) -> str:
    if button == BACK:
        return BACK
    elif button == OCT:
        return OCT
    elif button.startswith("/"):
        return DIV
    elif button.startswith("*"):
        return MULTIPLY
    elif len(button) == 1:
        return DIGIT
    else:
        return SWAP

def apply_button(button: str, num: int) -> int:
    type = check_button_type(button)
    if type == BACK:
        return num // 10
    elif type == OCT:
        power = 0
        curr = 0
        while num > 0:
            remainder = num % 8
            curr += remainder * (10 ** power)
            num //= 8
            power += 1
        return curr
    elif type == DIGIT:
        return num * 10 + int(button)
    elif type == DIV:
        return num // int(button[1:])
    elif type == MULTIPLY:
        return num * int(button[1:])
    elif type == SWAP:
        curr = 0
        # SWAP button is rep as candidate->target
        candidate, target = int(button[0]), int(button[-1])

        if num == 0:
            return target if candidate == 0 else 0

        power = 0
        while num > 0:
            remainder = num % 10
            if remainder == candidate:
                remainder = target
            curr += remainder * (10 ** power)
            num //= 10
            power += 1
        return curr

def generate_nums(instructions: list[str]) -> set[int]:
    nums = set()
    queue = deque([(0, [])])

    while queue:
        num, ops = queue.popleft()
        if num in nums:
            continue
        nums.add(num)
        if len(ops) >= MAX_OPS:
            continue
        for button in instructions:
            new_num = apply_button(button, num)
            queue.append((new_num, ops + [button]))
    
    return nums

def generate_nums_part2(instructions: list[str]) -> set[int]:
    nums = set()
    queue = deque([0])

    while queue:
        num = queue.popleft()
        if num in nums:
            continue
        nums.add(num)
        for button in instructions:
            new_num = apply_button(button, num)
            if new_num >= MAX_DIGITS:
                continue
            queue.append(new_num)
    
    return nums

def solve_part1(input: str) -> int:
    instructions = normalise_input(input)
    print(instructions)
    nums = generate_nums(instructions)
    print(nums)
    return sum(nums)

def solve_part2(input: str) -> int:
    instructions = normalise_input(input)
    nums = generate_nums_part2(instructions)
    return sum(nums)

if __name__ == "__main__":
    # print(f"Part 1: {solve_part1(input)}")
    print(f"Part 2: {solve_part2(input)}")