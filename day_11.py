import os
import re

from dotenv import load_dotenv


INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (?P<add>[+-]?\d+)|(?P<subtract_from>[+-]?\d+) - acc)"
    r"(?: if acc (?P<comparison>[<>]) (?P<threshold>[+-]?\d+))?"
)


def run_instructions(data: str) -> int:
    accumulator = 2026

    for line_number, line in enumerate(data.splitlines(), start=1):
        match = INSTRUCTION.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid instruction on line {line_number}: {line!r}")

        comparison = match.group("comparison")
        if comparison is not None:
            threshold = int(match.group("threshold"))
            if comparison == ">" and accumulator <= threshold:
                continue
            if comparison == "<" and accumulator >= threshold:
                continue

        add = match.group("add")
        if add is not None:
            accumulator += int(add)
        else:
            accumulator = int(match.group("subtract_from")) - accumulator

    return accumulator


if __name__ == "__main__":
    load_dotenv()
    data = os.getenv("11.1_input")
    if data is None:
        raise ValueError("Missing 11.1_input in the environment")
    print(run_instructions(data))
