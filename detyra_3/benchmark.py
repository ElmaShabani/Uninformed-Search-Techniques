"""Compare both chess searches on the required endgame at depths 1 to 4."""

import argparse
from pathlib import Path
from statistics import median
from typing import Callable

import chess

from chess_search import SearchResult, alpha_beta, endgame, minimax


Search = Callable[[chess.Board, int], SearchResult]
ALGORITHMS: tuple[tuple[str, Search], ...] = (
    ("MiniMax", minimax),
    ("Alpha-Beta", alpha_beta),
)


def measure(
    board: chess.Board, depth: int, repeats: int
) -> dict[str, tuple[SearchResult, float]]:
    runs: dict[str, list[SearchResult]] = {name: [] for name, _ in ALGORITHMS}

    for trial in range(repeats):
        # Alternate which search runs first to reduce measurement-order bias.
        order = ALGORITHMS if trial % 2 == 0 else reversed(ALGORITHMS)
        for name, run in order:
            runs[name].append(run(board, depth))

    results = {
        name: (samples[0], median(result.elapsed_ms for result in samples))
        for name, samples in runs.items()
    }
    plain, _ = results["MiniMax"]
    pruned, _ = results["Alpha-Beta"]
    if (plain.score, plain.best_move) != (pruned.score, pruned.best_move):
        raise RuntimeError(f"Searches disagree at depth {depth} for {board.fen()}")
    if pruned.nodes_explored > plain.nodes_explored:
        raise RuntimeError("Alpha-Beta explored more nodes than MiniMax")
    return results


def benchmark(repeats: int) -> str:
    lines = [
        "# Rezultatet e Detyrës 3",
        "",
        f"Koha tregon medianën e {repeats} matjeve për çdo rast. Të dy algoritmet kanë të njëjtin "
        "vlerësim dhe rend lëvizjesh. Koha mat vetëm kërkimin. Vlera pozitive favorizon të bardhën.",
        "",
    ]
    for side, label in ((chess.WHITE, "E bardha"), (chess.BLACK, "E zeza")):
        board = endgame(side)
        lines.extend([
            f"## {label} në radhë",
            "",
            "| Thellësia | Algoritmi | Nyje | Koha (ms) | Lëvizja | PV | Vlera (cp) "
            "| Më pak nyje | Përshpejtimi |",
            "| ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |",
        ])
        for depth in range(1, 5):
            results = measure(board, depth, repeats)
            plain, plain_ms = results["MiniMax"]
            for name, (result, elapsed_ms) in results.items():
                best = board.san(result.best_move) if result.best_move else "—"
                pv = board.variation_san(result.variation) or "—"
                reduction = "—"
                speedup = "—"
                if name == "Alpha-Beta":
                    reduction = f"{100 * (1 - result.nodes_explored / plain.nodes_explored):.1f}%"
                    speedup = f"{plain_ms / elapsed_ms:.2f}×" if elapsed_ms else "—"
                lines.append(
                    f"| {depth} | {name} | {result.nodes_explored} | {elapsed_ms:.3f} "
                    f"| {best} | {pv} | {result.score:+d} | {reduction} | {speedup} |"
                )
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=5, help="Measurements per scenario")
    parser.add_argument("--output", type=Path, help="Write the comparison as Markdown")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")

    report = benchmark(args.repeats)
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
