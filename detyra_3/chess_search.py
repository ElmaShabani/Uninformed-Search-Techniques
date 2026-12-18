"""Analyze the assignment's endgame with MiniMax and Alpha-Beta Pruning."""

import argparse
from dataclasses import dataclass
from math import inf
from time import perf_counter

import chess


ENDGAME_FEN = "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1"
MATE_SCORE = 100_000
MATERIAL = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}


@dataclass(frozen=True)
class SearchResult:
    score: int
    variation: tuple[chess.Move, ...]
    nodes_explored: int
    elapsed_ms: float

    @property
    def best_move(self) -> chess.Move | None:
        return self.variation[0] if self.variation else None


def endgame(side: chess.Color) -> chess.Board:
    board = chess.Board(ENDGAME_FEN)
    board.turn = side
    if not board.is_valid():
        raise ValueError(f"Invalid assignment position: {board.fen()}")
    return board


def king_safety(board: chess.Board, color: chess.Color) -> int:
    king = board.king(color)
    # A legal position has one king for each side.
    if king is None:
        raise ValueError("Missing king")
    exposed = sum(
        board.is_attacked_by(not color, square)
        for square in board.attacks(king)
    )
    return -8 * exposed - 25 * board.is_attacked_by(not color, king)


def evaluate(board: chess.Board) -> int:
    """Score a non-terminal position in centipawns from White's side."""
    score = king_safety(board, chess.WHITE) - king_safety(board, chess.BLACK)
    for square, piece in board.piece_map().items():
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        centrality = 14 - abs(2 * file - 7) - abs(2 * rank - 7)
        value = MATERIAL[piece.piece_type]
        if piece.piece_type != chess.KING:
            value += centrality
        if piece.piece_type == chess.PAWN:
            advance = rank - 1 if piece.color == chess.WHITE else 6 - rank
            value += 5 * advance
        score += value if piece.color == chess.WHITE else -value
    return score


def terminal_score(board: chess.Board, ply: int) -> int | None:
    outcome = board.outcome(claim_draw=False)
    if outcome is None:
        return None
    if outcome.winner is None:
        return 0
    value = MATE_SCORE - ply
    return value if outcome.winner == chess.WHITE else -value


def minimax(board: chess.Board, depth: int) -> SearchResult:
    """Choose the best move under the evaluation at the given ply depth."""
    return search(board, depth, prune=False)


def alpha_beta(board: chess.Board, depth: int) -> SearchResult:
    """Compute the MiniMax result while pruning branches behind a bound."""
    return search(board, depth, prune=True)


def search(board: chess.Board, depth: int, *, prune: bool) -> SearchResult:
    if depth < 0:
        raise ValueError("Search depth cannot be negative")

    nodes = 0

    def visit(
        remaining: int, ply: int, alpha: float, beta: float
    ) -> tuple[int, tuple[chess.Move, ...]]:
        nonlocal nodes
        nodes += 1
        terminal = terminal_score(board, ply)
        if terminal is not None:
            return terminal, ()
        if remaining == 0:
            return evaluate(board), ()

        maximizing = board.turn == chess.WHITE
        best_score = None
        best_line = ()
        for move in board.legal_moves:
            board.push(move)
            try:
                score, reply = visit(remaining - 1, ply + 1, alpha, beta)
            finally:
                board.pop()
            if best_score is None or (score > best_score if maximizing else score < best_score):
                best_score = score
                best_line = (move, *reply)

            if prune:
                if maximizing:
                    alpha = max(alpha, score)
                else:
                    beta = min(beta, score)
                if alpha >= beta:
                    break

        # A position without legal moves is detected by terminal_score().
        assert best_score is not None
        return best_score, best_line

    start = perf_counter()
    score, variation = visit(depth, 0, -inf, inf)
    elapsed_ms = (perf_counter() - start) * 1000
    return SearchResult(score, variation, nodes, elapsed_ms)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=("white", "black", "both"), default="both")
    parser.add_argument("--algorithm", choices=("minimax", "alpha-beta", "both"), default="both")
    parser.add_argument("--depth", type=int, default=2, help="Search depth in individual moves")
    args = parser.parse_args()
    if args.depth < 1:
        parser.error("--depth must be at least 1")

    sides = ("white", "black") if args.side == "both" else (args.side,)
    algorithms = (
        ("minimax", "MiniMax", minimax),
        ("alpha-beta", "Alpha-Beta", alpha_beta),
    )
    for side in sides:
        board = endgame(chess.WHITE if side == "white" else chess.BLACK)
        print(f"{side.title()} to move | FEN: {board.fen()}")
        for key, name, run in algorithms:
            if args.algorithm not in ("both", key):
                continue
            result = run(board, args.depth)
            print(f"{name} | depth {args.depth}")
            print(f"  Best Move: {board.san(result.best_move) if result.best_move else '-'}")
            print(f"  Nodes Explored: {result.nodes_explored}")
            print(f"  Execution Time: {result.elapsed_ms:.3f} ms")
            print(f"  Principal Variation: {board.variation_san(result.variation) or '-'}")
            print(f"  Evaluation Score: {result.score:+d} cp (White perspective)")


if __name__ == "__main__":
    main()
