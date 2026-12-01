"""Encode the 100-guest seating problem as DIMACS CNF."""

import argparse
from itertools import combinations
import json
from pathlib import Path


class CNF:
    def __init__(self, variables):
        self.variables = variables
        self.clauses = []
        self.definitions = []

    def add(self, *literals):
        self.clauses.append(literals)

    def at_most(self, literals, maximum):
        """S[i,j] is true exactly when at least j of the first i literals hold."""
        if maximum >= len(literals):
            return
        previous = {}
        for index, literal in enumerate(literals, 1):
            current = {}
            for j in range(1, min(index, maximum + 1) + 1):
                self.variables += 1
                y = self.variables
                current[j] = y
                a = previous.get(j)
                b = previous.get(j - 1)
                prefix = (-y,) if a is None else (-y, a)
                # y <-> a OR (b AND literal), with b=true for j=1.
                self.definitions.append((y, a, b, literal, j == 1))
                if a is not None:
                    self.add(-a, y)
                if j == 1:
                    self.add(-literal, y)
                else:
                    self.add(-b, -literal, y)
                    self.add(*prefix, b)
                self.add(*prefix, literal)
            previous = current
        self.add(-previous[maximum + 1])

    def witness_satisfies(self, true_variables):
        true_variables = set(true_variables)

        def holds(literal):
            return (abs(literal) in true_variables) == (literal > 0)

        for y, a, b, literal, first in self.definitions:
            if a in true_variables or ((first or b in true_variables) and holds(literal)):
                true_variables.add(y)
        return all(any(holds(literal) for literal in clause) for clause in self.clauses)

    def write(self, path):
        with path.open("w", encoding="ascii") as output:
            print(f"p cnf {self.variables} {len(self.clauses)}", file=output)
            for clause in self.clauses:
                print(*clause, 0, file=output)


GUEST_COUNT = 100
TABLE_COUNT = 10


def variable(guest, table):
    """Guest and table indices are 1-based."""
    return (guest - 1) * TABLE_COUNT + table


def encode(genders, apart, together):
    guests = range(1, GUEST_COUNT + 1)
    tables = range(1, TABLE_COUNT + 1)
    if len(genders) != GUEST_COUNT or any(g not in ("F", "M") for g in genders):
        raise ValueError("Expected a list of 100 labels F or M, in guest order")
    for pairs in (apart, together):
        if any(len(pair) != 2 or any(type(i) is not int or i not in guests for i in pair)
               for pair in pairs):
            raise ValueError("Expected pairs of guest IDs from 1 through 100")

    cnf = CNF(GUEST_COUNT * TABLE_COUNT)
    for guest in guests:
        choices = [variable(guest, table) for table in tables]
        cnf.add(*choices)
        for a, b in combinations(choices, 2):
            cnf.add(-a, -b)
    for table in tables:
        cnf.at_most([variable(guest, table) for guest in guests], 10)
        for gender in ("F", "M"):
            cnf.at_most([variable(guest, table) for guest in guests
                         if genders[guest - 1] == gender], 6)
        for a, b in apart:
            cnf.add(-variable(a, table), -variable(b, table))
        for a, b in together:
            x, y = variable(a, table), variable(b, table)
            cnf.add(-x, y)
            cnf.add(x, -y)
    return cnf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", type=Path, default=Path(__file__).with_name("data") / "seating.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.instance.read_text())
    cnf = encode(data["genders"], data["apart"], data["together"])
    print(f"CNF: {cnf.variables} variables, {len(cnf.clauses)} clauses")
    if "witness" in data:
        witness = data["witness"]
        if len(witness) != GUEST_COUNT or any(type(t) is not int or not 1 <= t <= TABLE_COUNT
                                              for t in witness):
            raise ValueError("Witness must list one valid table per guest")
        if not cnf.witness_satisfies(variable(i, t) for i, t in enumerate(witness, 1)):
            raise ValueError("The witness does not satisfy the formula")
        print("SAT: witness verified")
        for table in range(1, TABLE_COUNT + 1):
            seated = [f"G{i}" for i, assigned in enumerate(witness, 1) if assigned == table]
            print(f"  Table {table}: {', '.join(seated)}")
    if args.output:
        cnf.write(args.output)
        print(f"DIMACS: {args.output}")


if __name__ == "__main__":
    main()
