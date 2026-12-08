import os
from dotenv import load_dotenv
from math import isqrt

load_dotenv()

seed = os.getenv("8.1_seed")
start = int(os.getenv("8.1_start"))
length = int(os.getenv("8.1_length"))
PAD = 100000000000000

test_seed = "abcde"
test_start = 60
test_length = 8

def gen_password(seed: str, start: int, length:int) -> str:
    step = 1
    curr = seed
    while len(curr) < start + length + 1:
        curr = curr + curr[step - 1:step + step - 1][::-1]
        # print(f"adding {curr[step - 1:step + step - 1][::-1]}")
        step += 1
    return curr[start - 1:start + length - 1]

def find_char(seed: str, pos: int) -> str:
    n = len(seed)

    # Find smallest step k st n + k(k + 1) // 2 > pos
    while pos > n:
        d = pos - n
        k = (isqrt(8 * d + 1) - 1) // 2

        if k * (k + 1) // 2 < d:
            k += 1

        # Length of string before step k
        L = n + k * (k - 1) // 2
        # Map position to its source
        pos = L + 2 * k - pos
    return seed[pos - 1]

def gen_password_recursive(seed: str, start: int, length:int) -> str:
    return "".join(find_char(seed, pos) for pos in range(start, start + length))


if __name__ == "__main__":
    # print(gen_password(seed, start, length))
    print(gen_password_recursive(seed, start + PAD, length))