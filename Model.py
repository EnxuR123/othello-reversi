import pygame

SIZE = 8
E = 0
B = 1
W = -1

DIRECTIONS = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1)
]

def create_board():
    board = [[E for _ in range(SIZE)] for _ in range(SIZE)]

    board[3][3] = W
    board[3][4] = B
    board[4][3] = B
    board[4][4] = W

    return board
def valid(row,col):
    if (0<=row<SIZE) and (0<=col<SIZE):
        return True
    else:
        return False

def get_flips(board, row, col, player):
    if not valid(row, col) or board[row][col] != E:
        return []
    
    flips = []
    opponent = -player
    for dr, dc in DIRECTIONS:
        r=row+dr
        c=col+dc
        temp_flip=[]
        while (valid(r, c) and board[r][c] == opponent):
            temp_flip.append((r, c))
            r += dr
            c += dc
        if valid(r, c) and board[r][c] == player and temp_flip:
            for i in temp_flip:
                flips.append(i)
    return flips

def legal(board, player):
    moves = []

    for r in range(SIZE):
        for c in range(SIZE):
            if get_flips(board, r, c, player):
                moves.append((r, c))

    return moves

def move(board, move, player):
    row, col = move
    flip = get_flips(board, row, col, player)

    if not flip:
        return False

    board[row][col] = player
    for r, c in flip:
        board[r][c] = player

    return True

def game_is_over(board):
    return (
        len(legal(board, B)) == 0
        and len(legal(board, W)) == 0
    )

def count_pieces(board):
    black = sum(row.count(B) for row in board)
    white = sum(row.count(W) for row in board)

    return black, white