"""Solve a 9x9 Killer Sudoku CSP with propagation and MRV backtracking."""

import argparse
from functools import lru_cache
from itertools import combinations, permutations, islice
import json
from pathlib import Path


DIGITS = frozenset(range(1, 10))
UNITS = (
    [tuple(9 * r + c for c in range(9)) for r in range(9)]
    + [tuple(9 * r + c for r in range(9)) for c in range(9)]
    + [tuple(9 * (r + i) + c + j for i in range(3) for j in range(3))
       for r in range(0, 9, 3) for c in range(0, 9, 3)]
)


def parse(data):
    cages, seen = [], set()
    for cage in data["cages"]:
        cells = []
        for row, col in cage["cells"]:
            if not (1 <= row <= 9 and 1 <= col <= 9):
                raise ValueError("Cage cell is outside the grid")
            cell = 9 * (row - 1) + col - 1
            if cell in seen:
                raise ValueError("Cages must be disjoint")
            cells.append(cell)
            seen.add(cell)
        total = cage["sum"]
        if type(total) is not int or not 1 <= len(cells) <= 9:
            raise ValueError("Each cage needs an integer sum and 1–9 cells")
        cages.append((tuple(cells), total))
    if len(seen) != 81:
        raise ValueError("Cages must cover all 81 cells")
    return cages


@lru_cache(maxsize=None)
def cage_tuples(size, total):
    return tuple(order
                 for digits in combinations(range(1, 10), size) if sum(digits) == total
                 for order in permutations(digits))


def propagate(domains, constraints):
    while True:
        before = sum(map(len, domains))
        for unit in UNITS:
            fixed = [next(iter(domains[cell])) for cell in unit if len(domains[cell]) == 1]
            fixed_values = set(fixed)
            if len(fixed) != len(fixed_values):
                return False
            for cell in unit:
                if len(domains[cell]) > 1:
                    domains[cell].difference_update(fixed_values)
                    if not domains[cell]:
                        return False
            for digit in DIGITS - fixed_values:
                positions = [cell for cell in unit if digit in domains[cell]]
                if not positions:
                    return False
                if len(positions) == 1:
                    domains[positions[0]] = {digit}

        for cells, options in constraints:
            cell_domains = [domains[cell] for cell in cells]
            support = [set() for _ in cells]
            for order in options:
                if all(value in domain for value, domain in zip(order, cell_domains)):
                    for allowed, value in zip(support, order):
                        allowed.add(value)
            if not support[0]:
                return False
            for cell, allowed in zip(cells, support):
                domains[cell] = allowed
        if sum(map(len, domains)) == before:
            return True


def solve(cages, limit=2):
    constraints = [(cells, cage_tuples(len(cells), total)) for cells, total in cages]
    nodes = 0

    def search(domains):
        nonlocal nodes
        nodes += 1
        if not propagate(domains, constraints):
            return
        undecided = [cell for cell in range(81) if len(domains[cell]) > 1]
        if not undecided:
            yield tuple(next(iter(domain)) for domain in domains)
            return
        cell = min(undecided, key=lambda index: len(domains[index]))
        for value in sorted(domains[cell]):
            child = [domain.copy() for domain in domains]
            child[cell] = {value}
            yield from search(child)

    solutions = list(islice(search([set(DIGITS) for _ in range(81)]), limit))
    return solutions, nodes


def valid(grid, cages):
    return (
        len(grid) == 81
        and all({grid[cell] for cell in unit} == DIGITS for unit in UNITS)
        and all(sum(grid[cell] for cell in cells) == total
                and len({grid[cell] for cell in cells}) == len(cells)
                for cells, total in cages)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path, nargs="?",
                        default=Path(__file__).with_name("data") / "killer.json")
    args = parser.parse_args()
    cages = parse(json.loads(args.instance.read_text()))
    solutions, nodes = solve(cages)
    if not solutions:
        print(f"UNSAT | {nodes} search nodes")
        return
    if not all(valid(grid, cages) for grid in solutions):
        raise RuntimeError("Invalid Sudoku solution")
    status = "unique solution" if len(solutions) == 1 else "at least two solutions"
    print(f"Killer Sudoku: {status} | {len(cages)} cages | {nodes} search nodes")
    for row in range(9):
        print(*solutions[0][9 * row:9 * (row + 1)])


if __name__ == "__main__":
    main()
