"""Approximate the ESA SpOC 3 Torso Decompositions Pareto front."""

import argparse
import json
from math import exp
from pathlib import Path
from random import Random
from time import perf_counter


PROBLEM_SIZES = {"small-graph": 1357, "medium-graph": 1399, "large-graph": 2426}
DEMO = "0 1\n0 2\n1 6\n2 8\n3 8\n3 9\n4 5\n4 6\n4 7\n"
MAX_WIDTH = 500


def read_graph(text):
    edges = [tuple(map(int, line.split()))
             for raw in text.splitlines() if (line := raw.split("#", 1)[0].strip())]
    if not edges or any(len(edge) != 2 or min(edge) < 0 or edge[0] == edge[1]
                        for edge in edges):
        raise ValueError("Expected a nonempty edge list with two distinct nonnegative IDs per line")
    n = 1 + max(max(edge) for edge in edges)
    graph = [0] * n
    for u, v in edges:
        graph[u] |= 1 << v
        graph[v] |= 1 << u
    return graph


def eliminate(graph, vertex, live):
    neighbors = graph[vertex] & live
    pending = neighbors
    while pending:
        bit = pending & -pending
        pending ^= bit
        graph[bit.bit_length() - 1] |= neighbors ^ bit
    return neighbors.bit_count()


def greedy_order(graph, rng=None):
    graph = graph.copy()
    ranks = list(range(len(graph)))
    if rng is not None:
        rng.shuffle(ranks)
    live = (1 << len(graph)) - 1
    remaining = set(range(len(graph)))
    order = []
    while remaining:
        vertex = min(remaining, key=lambda v: ((graph[v] & live).bit_count(), ranks[v]))
        remaining.remove(vertex)
        live ^= 1 << vertex
        eliminate(graph, vertex, live)
        order.append(vertex)
    return tuple(order)


def points(graph, order):
    """Return the nondominated (threshold, width) points for this ordering."""
    graph = graph.copy()
    live = (1 << len(graph)) - 1
    degrees = []
    for vertex in order:
        live ^= 1 << vertex
        degree = (graph[vertex] & live).bit_count()
        if degree > MAX_WIDTH:
            return [(0, MAX_WIDTH + 1)]
        degrees.append(eliminate(graph, vertex, live))

    width = 0
    for t in range(len(order) - 1, -1, -1):
        degrees[t] = width = max(width, degrees[t])
    return [(t, width) for t, width in enumerate(degrees) if t == 0 or width < degrees[t - 1]]


def include(archive, candidates, order):
    for t, width in candidates:
        if t not in archive or width < archive[t][0]:
            archive[t] = (width, order)
    best_width = float("inf")
    for t in sorted(archive):
        width, _ = archive[t]
        if width >= best_width:
            del archive[t]
        else:
            best_width = width


def hypervolume(front, n):
    area, previous_width = 0, n
    for t, width in front:
        if width < previous_width:
            area += (n - t) * (previous_width - width)
            previous_width = width
    return area


def neighbor(order, rng):
    first = rng.randrange(len(order) - 1)
    last = rng.randrange(first + 1, min(len(order), first + 17))
    modified = list(order)
    if rng.random() < 0.5:
        modified[first], modified[last] = modified[last], modified[first]
    else:
        modified.insert(first, modified.pop(last))
    return tuple(modified)


def search(graph, initial, method, steps, seed):
    rng = Random(seed)
    n = len(graph)
    order = initial
    candidates = points(graph, order)
    current = hypervolume(candidates, n)
    archive = {}
    include(archive, candidates, order)
    start_temperature = max(1, n * candidates[0][1] * 0.02)
    restart_interval = max(1, steps // 4)

    for step in range(steps):
        restart = step > 0 and step % restart_interval == 0
        trial = greedy_order(graph, rng) if restart else neighbor(order, rng)
        candidates = points(graph, trial)
        include(archive, candidates, trial)
        score = hypervolume(candidates, n)
        cooling = (step % restart_interval) / restart_interval
        temperature = start_temperature * 0.01 ** cooling
        if restart or score >= current or (method == "anneal" and
                                          rng.random() < exp((score - current) / temperature)):
            order, current = trial, score

    return archive


def submission_points(archive, n, limit=20):
    kept = sorted((t, width) for t, (width, _) in archive.items())
    while len(kept) > limit:
        losses = []
        for index, (t, width) in enumerate(kept):
            previous_width = kept[index - 1][1] if index else n
            next_t = kept[index + 1][0] if index + 1 < len(kept) else n
            losses.append((next_t - t) * (previous_width - width))
        del kept[min(range(len(kept)), key=losses.__getitem__)]
    return kept


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path, nargs="?")
    parser.add_argument("--method", choices=("both", "hill", "anneal"), default="both")
    parser.add_argument("--steps", type=int, default=240, help="Candidates per method")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, help="Write decision vectors as JSON")
    parser.add_argument("--problem", choices=PROBLEM_SIZES,
                        help="Wrap output in the ESA submission format for this instance")
    args = parser.parse_args()
    if args.steps < 0:
        parser.error("--steps must be nonnegative")
    graph = read_graph(args.graph.read_text() if args.graph else DEMO)
    n = len(graph)
    if args.problem and n != PROBLEM_SIZES[args.problem]:
        parser.error(f"{args.problem} requires a graph with {PROBLEM_SIZES[args.problem]} vertices")
    print(f"Torso: {n} vertices, {sum(mask.bit_count() for mask in graph) // 2} edges")
    initial = greedy_order(graph)
    baseline = points(graph, initial)
    print(f"Min-degree baseline HV: {hypervolume(baseline, n)}")
    final = {t: (width, initial) for t, width in baseline}
    for method in ("hill", "anneal") if args.method == "both" else (args.method,):
        start = perf_counter()
        archive = search(graph, initial, method, args.steps, args.seed)
        front = sorted((t, width) for t, (width, _) in archive.items())
        print(f"{method}: HV={hypervolume(front, n)} | {len(front)} points | "
              f"{perf_counter() - start:.3f}s")
        for t, (width, order) in archive.items():
            include(final, [(t, width)], order)

    front = submission_points(final, n)
    print(f"Combined HV (up to 20 points): {hypervolume(front, n)}")
    print("  threshold  torso size  width")
    for t, width in front:
        print(f"  {t:9d}  {n - t:10d}  {width:5d}")
    if args.output:
        vectors = [[*final[t][1], t] for t, _ in front]
        output = [{"decisionVector": vectors, "problem": args.problem,
                   "challenge": "spoc-3-torso-decompositions"}] if args.problem else vectors
        args.output.write_text(json.dumps(output) + "\n")
        print(f"Decision vectors: {args.output}")


if __name__ == "__main__":
    main()
