import math
from Model import *

DEFAULT_DEPTH = 6

POSITION_WEIGHTS = [
    [100, -20, 10, 5, 5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [10, -2, 5, 1, 1, 5, -2, 10],
    [5, -2, 1, 0, 0, 1, -2, 5],
    [5, -2, 1, 0, 0, 1, -2, 5],
    [10, -2, 5, 1, 1, 5, -2, 10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10, 5, 5, 10, -20, 100],
]


def evaluate(board, player):
    opponent = -player

    if game_is_over(board):
        black, white = count_pieces(board)
        difference = (black - white) * player
        if difference > 0:
            return math.inf
        if difference < 0:
            return -math.inf
        return 0

    score = 0
    for r in range(SIZE):
        for c in range(SIZE):
            cell = board[r][c]
            if cell == player:
                score += POSITION_WEIGHTS[r][c]
            elif cell == opponent:
                score -= POSITION_WEIGHTS[r][c]

    my_moves = len(legal(board, player))
    opp_moves = len(legal(board, opponent))
    score += (my_moves - opp_moves) * 5

    for row in board:
        player_count = row.count(player)
        opponent_count = row.count(opponent)
        score += (player_count - opponent_count)

    return score


def order_moves(moves):
    return sorted(moves, key=lambda pos: POSITION_WEIGHTS[pos[0]][pos[1]], reverse=True)


def alphabeta(board, depth, player, ai_player,alpha=-math.inf, beta=math.inf, passed=False):

    if depth <= 0 or game_is_over(board):
        return evaluate(board, ai_player), None

    moves = legal(board, player)
    if not moves:
        if passed:
            return evaluate(board, ai_player), None
        return alphabeta(board, depth - 1, -player, ai_player, alpha, beta, True)

    ordered_moves = order_moves(moves)
    is_maximizing = player == ai_player

    if is_maximizing:
        best_score = -math.inf
        best_move = ordered_moves[0]

        for m in ordered_moves:
            next_board = [row[:] for row in board]
            move(next_board, m, player)

            eval_score, _ = alphabeta(next_board, depth - 1, -player, ai_player, alpha, beta, False)

            if eval_score > best_score:
                best_score = eval_score
                best_move = m

            alpha = max(alpha, best_score)

            if beta <= alpha:
                break

    else:
        best_score = math.inf
        best_move = ordered_moves[0]

        for m in ordered_moves:
            next_board = [row[:] for row in board]
            move(next_board, m, player)

            eval_score, _ = alphabeta(next_board, depth - 1, -player, ai_player, alpha, beta, False)

            if eval_score < best_score:
                best_score = eval_score
                best_move = m

            beta = min(beta, best_score)

            if beta <= alpha:
                break

    return best_score, best_move