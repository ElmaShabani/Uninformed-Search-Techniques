"""Solve Blocked N-Queens with A* using interchangeable heuristics."""

import argparse
from heapq import heappop, heappush
from itertools import count
from math import inf
from pathlib import Path
import re
from time import perf_counter


BENCHMARK = "num(1). num(2). num(3). num(4). block(1,1). block(2,2). block(4,3)."


def parse_facts(text):
    text = re.sub(r"%[^\n]*", "", text)
    pattern = r"(num|block)\s*\(\s*(\d+)\s*(?:,\s*(\d+)\s*)?\)\s*\."
    numbers, blocked = set(), set()
    for kind, first, second in re.findall(pattern, text):
        if kind == "num" and not second:
            numbers.add(int(first))
        elif kind == "block" and second:
            blocked.add((int(first), int(second)))
        else:
            raise ValueError("Invalid ASP fact arity")
    if re.sub(pattern, "", text).strip() or not numbers:
        raise ValueError("Expected num(i). and block(r,c). facts")
    if numbers != set(range(1, len(numbers) + 1)):
        raise ValueError("Board indices must run consecutively from 1 to N")
    if any(r not in numbers or c not in numbers for r, c in blocked):
        raise ValueError("Blocked square lies outside the board")
    return len(numbers), {(r - 1, c - 1) for r, c in blocked}


def domains(n, blocked, state):
    occupied = set(state)
    descending = {r - c for r, c in enumerate(state)}
    ascending = {r + c for r, c in enumerate(state)}
    return [
        tuple(c for c in range(n)
              if c not in occupied and (r, c) not in blocked
              and r - c not in descending and r + c not in ascending)
        for r in range(len(state), n)
    ]


def covers_rows(options):
    """Check whether each remaining row can receive a distinct column."""
    column_owner = {}

    def augment(row, seen):
        for col in options[row]:
            if col in seen:
                continue
            seen.add(col)
            if col not in column_owner or augment(column_owner[col], seen):
                column_owner[col] = row
                return True
        return False

    return all(augment(row, set()) for row in sorted(range(len(options)),
                                                    key=lambda row: len(options[row])))


HEURISTICS = ("zero", "remaining", "forward", "matching")


def estimate(n, blocked, state, heuristic):
    if heuristic == "zero":
        return 0
    remaining = n - len(state)
    if heuristic == "remaining":
        return remaining
    options = domains(n, blocked, state)
    if any(not domain for domain in options):
        return inf
    if heuristic == "matching" and not covers_rows(options):
        return inf
    return remaining


def solve(n, blocked, heuristic="matching"):
    if heuristic not in HEURISTICS:
        raise ValueError(f"Unknown heuristic {heuristic!r}")
    sequence = count()
    frontier = []
    expanded = pruned = 0

    def enqueue(state):
        nonlocal pruned
        cost = len(state)
        h = estimate(n, blocked, state, heuristic)
        if h == inf:
            pruned += 1
            return
        heappush(frontier, (cost + h, -cost, next(sequence), state))

    enqueue(())
    while frontier:
        _, _, _, state = heappop(frontier)
        if len(state) == n:
            return state, expanded, pruned
        expanded += 1
        for col in domains(n, blocked, state)[0]:
            enqueue((*state, col))
    return None, expanded, pruned


def valid(n, blocked, state):
    return (
        len(state) == n
        and set(state) == set(range(n))
        and len({r - c for r, c in enumerate(state)}) == n
        and len({r + c for r, c in enumerate(state)}) == n
        and all((r, c) not in blocked for r, c in enumerate(state))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path, nargs="?")
    parser.add_argument("--heuristic", choices=("all", *HEURISTICS), default="all")
    args = parser.parse_args()
    if args.instance:
        instances = {args.instance.name: parse_facts(args.instance.read_text())}
    else:
        instances = {
            "KU Leuven example": parse_facts(BENCHMARK),
            "8-Queens with blocked squares": (8, {(0, 0), (3, 3), (7, 7), (4, 2)}),
            "Hall deficiency": (4, {(r, c) for r in (0, 1) for c in (1, 2, 3)}),
        }
    for name, (n, blocked) in instances.items():
        print(name)
        for heuristic in HEURISTICS if args.heuristic == "all" else (args.heuristic,):
            start = perf_counter()
            state, expanded, pruned = solve(n, blocked, heuristic)
            elapsed = perf_counter() - start
            if state is not None and not valid(n, blocked, state):
                raise RuntimeError("Invalid queen placement")
            result = "UNSAT" if state is None else " ".join(
                f"queen({r + 1},{c + 1})." for r, c in enumerate(state))
            print(f"  {heuristic:9s} expanded={expanded:4d} pruned={pruned:3d} "
                  f"time={elapsed:.6f}s | {result}")


if __name__ == "__main__":
    main()
