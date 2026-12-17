import asyncio
import pygame
from Agent import alphabeta
from Model import *

WIDTH, HEIGHT = 640, 720
BOARD_SIZE, CELL_SIZE = 8, 75
MARGIN_X, MARGIN_Y = 20, 80
AI_DEPTH = 6
MIN_DEPTH, MAX_DEPTH = 1, 8

GREEN = (40, 120, 70)
DARK_GREEN = (20, 90, 50)
BLACK_COLOR = (20, 20, 20)
WHITE_COLOR = (245, 245, 245)
YELLOW = (255, 220, 0)
BACKGROUND = (35, 35, 35)

screen = None
font = None
small_font = None
large_font = None


def alpha_beta_move(board, player, depth):
    moves = legal(board, player)
    if not moves:
        return None
    _, best_move = alphabeta(board, depth, player, player)
    return best_move


AI_PLAYERS = {"alphabeta": ("Alpha-beta", alpha_beta_move)}
PLAYER_OPTIONS = ("human", *AI_PLAYERS)
PLAYER_LABELS = {
    "human": "Human",
    **{key: label for key, (label, _) in AI_PLAYERS.items()},
}


def draw_board(board, current_player, players, game_over=False, thinking=False):
    screen.fill(BACKGROUND)
    title = large_font.render("OTHELLO", True, WHITE_COLOR)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 25)))

    if not game_over and not thinking and players[current_player] == "human":
        moves = set(legal(board, current_player))
    else:
        moves = set()

    hover = get_clicked_square(pygame.mouse.get_pos())

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            x, y = MARGIN_X + col * CELL_SIZE, MARGIN_Y + row * CELL_SIZE
            square = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, GREEN, square)
            pygame.draw.rect(screen, DARK_GREEN, square, 1)
            center = square.center

            if board[row][col] in (B, W):
                color = BLACK_COLOR if board[row][col] == B else WHITE_COLOR
                pygame.draw.circle(screen, color, center, 29)
            elif (row, col) in moves:
                if (row, col) == hover:
                    ghost = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    color = BLACK_COLOR if current_player == B else WHITE_COLOR
                    pygame.draw.circle(ghost, (*color, 105), (CELL_SIZE // 2,) * 2, 29)
                    screen.blit(ghost, square)
                else:
                    pygame.draw.circle(screen, YELLOW, center, 7)

    black, white = count_pieces(board)
    score = font.render(f"Black: {black}    White: {white}", True, WHITE_COLOR)
    screen.blit(score, score.get_rect(center=(WIDTH // 2, 702)))

    color_name = "Black" if current_player == B else "White"
    controller = "Game Over" if game_over else PLAYER_LABELS[players[current_player]]
    if thinking:
        controller += " thinking..."
    status = font.render(f"{color_name}: {controller}", True, YELLOW)
    screen.blit(status, status.get_rect(center=(WIDTH // 2, 60)))


def draw_game_over(board, player_types):
    black, white = count_pieces(board)
    result = "Black wins!" if black > white else "White wins!" if white > black else "It's a tie!"
    draw_board(board, B, player_types, game_over=True)
    text = large_font.render(result, True, YELLOW)
    screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    restart = small_font.render("Press R to restart", True, YELLOW)
    screen.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 45)))
    pygame.display.flip()


def get_clicked_square(position):
    x, y = position
    col, row = (x - MARGIN_X) // CELL_SIZE, (y - MARGIN_Y) // CELL_SIZE
    return (row, col) if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE else None


async def choose_settings(initial_players, initial_depth):
    options = list(PLAYER_OPTIONS)
    selected = [player if player in options else "human" for player in initial_players]
    depth = max(MIN_DEPTH, min(MAX_DEPTH, initial_depth))
    player_buttons = [
        (pygame.Rect(110, y, 48, 44), pygame.Rect(482, y, 48, 44))
        for y in (195, 295)
    ]
    depth_down, depth_up = pygame.Rect(240, 430, 55, 48), pygame.Rect(345, 430, 55, 48)
    start = pygame.Rect(220, 555, 200, 60)
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
                continue

            for index, (left, right) in enumerate(player_buttons):
                current = options.index(selected[index])
                if left.collidepoint(event.pos):
                    selected[index] = options[(current - 1) % len(options)]
                elif right.collidepoint(event.pos):
                    selected[index] = options[(current + 1) % len(options)]

            if depth_down.collidepoint(event.pos):
                depth = max(MIN_DEPTH, depth - 1)
            elif depth_up.collidepoint(event.pos):
                depth = min(MAX_DEPTH, depth + 1)
            elif start.collidepoint(event.pos):
                return tuple(selected), depth

        screen.fill(BACKGROUND)
        screen.blit(large_font.render("OTHELLO", True, WHITE_COLOR), (245, 45))
        screen.blit(font.render("Choose players and AI depth", True, WHITE_COLOR), (175, 115))

        for index, color in enumerate(("Black", "White")):
            left, right = player_buttons[index]
            screen.blit(font.render(color, True, YELLOW), (285, left.y - 35))
            for button, arrow in ((left, "<"), (right, ">")):
                pygame.draw.rect(screen, GREEN, button, border_radius=6)
                text = font.render(arrow, True, WHITE_COLOR)
                screen.blit(text, text.get_rect(center=button.center))
            text = font.render(PLAYER_LABELS[selected[index]], True, WHITE_COLOR)
            screen.blit(text, text.get_rect(center=(320, left.centery)))

        screen.blit(font.render(f"Alpha-beta depth: {depth}", True, WHITE_COLOR), (220, 390))
        for button, label in ((depth_down, "-"), (depth_up, "+")):
            pygame.draw.rect(screen, GREEN, button, border_radius=6)
            text = large_font.render(label, True, WHITE_COLOR)
            screen.blit(text, text.get_rect(center=button.center))
        pygame.draw.rect(screen, YELLOW, start, border_radius=8)
        text = font.render("Start Game", True, BACKGROUND)
        screen.blit(text, text.get_rect(center=start.center))
        screen.blit(small_font.render("Higher depths take longer.", True, WHITE_COLOR), (220, 500))
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


def get_player_move(controller, board, player, depth):
    if controller == "human":
        return None
    _, chooser = AI_PLAYERS[controller]
    return chooser(board, player, depth)


async def play_game(player1, player2):
    global screen, font, small_font, large_font
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Othello")
    font = pygame.font.Font(None, 28)
    small_font = pygame.font.Font(None, 22)
    large_font = pygame.font.Font(None, 42)

    settings = await choose_settings((player1, player2), AI_DEPTH)
    if settings is None:
        pygame.quit()
        return

    (player1, player2), depth = settings
    players = {B: player1, W: player2}
    board = create_board()
    current_player = B
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r and game_is_over(board):
                board = create_board()
                current_player = B

            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and players[current_player] == "human"
                and not game_is_over(board)
            ):
                square = get_clicked_square(event.pos)
                if square in legal(board, current_player):
                    move(board, square, current_player)
                    current_player = -current_player

        if not running:
            break

        if game_is_over(board):
            draw_game_over(board, players)
            clock.tick(60)
            await asyncio.sleep(0)
            continue

        moves = legal(board, current_player)
        if not moves:
            current_player = -current_player
        elif players[current_player] == "human":
            draw_board(board, current_player, players)
            pygame.display.flip()
        else:
            draw_board(board, current_player, players, thinking=True)
            pygame.display.flip()
            await asyncio.sleep(0.05)
            ai_move = get_player_move(players[current_player], board, current_player, depth)
            move(board, ai_move, current_player)
            current_player = -current_player

        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()
