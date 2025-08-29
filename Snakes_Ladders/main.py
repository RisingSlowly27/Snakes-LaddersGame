import pygame, random, sys
 
pygame.init()
WIDTH, HEIGHT = 600, 700   # Extra space at bottom for UI
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snakes and Ladders")

# Load assets
board_img = pygame.image.load("Snakes_Ladders/assets/board.jpeg")
board_img = pygame.transform.scale(board_img, (WIDTH, WIDTH))  # board is square

# Dice
dice_imgs = [pygame.image.load(f"Snakes_Ladders/assets/dice/dice{i}.png") for i in range(1, 7)]
dice_imgs = [pygame.transform.scale(img, (80, 80)) for img in dice_imgs]

# Colors
RED   = (255, 0, 0)
BLUE  = (0, 0, 255)
GREEN = (0, 200, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW= (255, 200, 0)
PURPLE= (180, 0, 255)

font = pygame.font.SysFont(None, 40)

# Snakes & ladders
snakes = {16: 6, 48: 30, 64: 60, 79: 19, 93: 68, 95: 24, 97: 76, 98: 78}
ladders = {1: 38, 4: 14, 9: 31, 21: 42, 28: 84, 36: 44, 51: 67, 71: 91, 80: 100}

SQUARE_SIZE = 57

# Game state
player_pos = {}
players = []
colors = {}
turn = 0
winner = None
last_roll = 1
rolling = False
game_started = False

#KEYS
ROLL_KEY  = pygame.K_SPACE
REGEN_KEY = pygame.K_b

# --- Original image size ---
BOARD_ORIG_W, BOARD_ORIG_H = board_img.get_width(), board_img.get_height()

# Scale to WIDTH (600) × WIDTH (600)
board_img = pygame.transform.scale(board_img, (WIDTH, WIDTH))

# Scaling factors
SCALE_X = WIDTH / BOARD_ORIG_W
SCALE_Y = WIDTH / BOARD_ORIG_H

# Calibrate points (scaled to match 600×600 board)
P1  = (int(705 * SCALE_X), int(711 * SCALE_Y))   # center of square 1
P10 = (int(1211 * SCALE_X), int(711 * SCALE_Y))  # center of square 10
P91 = (int(1211 * SCALE_X), int(207 * SCALE_Y))  # center of square 91

X0, Y0 = P1
X_STEP = (P10[0] - P1[0]) / 9.0
Y_STEP = (P1[1] - P91[1]) / 9.0

# ----------------------------------
# Helpers
# ----------------------------------
def roll_dice():
    return random.randint(1, 6)

def move_player(player, roll):
    pos = player_pos[player] + roll
    if pos > 100:
        pos = 100 - (pos - 100)
    if pos in snakes:
        pos = snakes[pos]
    elif pos in ladders:
        pos = ladders[pos]
    player_pos[player] = pos

def get_coords(square):
    if square == 0:
        return (10, HEIGHT - 10)
    row = (square - 1) // 10
    col = (square - 1) % 10
    if row % 2 == 0:
        x = 15+(col * SQUARE_SIZE + SQUARE_SIZE // 2)
    else:
        x = WIDTH - (20+(col * SQUARE_SIZE + SQUARE_SIZE // 2))
    y = WIDTH - (row * SQUARE_SIZE + SQUARE_SIZE // 2) - 15
    return (x, y)


# ----------------------------------
# Draw UI
def generate_board(num_snakes=8, num_ladders=8):
    snakes = {}
    ladders = {}
    used = set()

    # Generate ladders
    while len(ladders) < num_ladders:
        start = random.randint(2, 90)
        end   = random.randint(start+5, 99)  # must go up
        if start not in used and end not in used:
            ladders[start] = end
            used.add(start)
            used.add(end)

    # Generate snakes
    while len(snakes) < num_snakes:
        head = random.randint(11, 99)
        tail = random.randint(2, head-5)  # must go down
        if head not in used and tail not in used and head != 100:
            snakes[head] = tail
            used.add(head)
            used.add(tail)

    return snakes, ladders

# ----------------------------------
def draw_game():
    screen.fill(WHITE)
    screen.blit(board_img, (0, 0))
    
    # --- Draw Ladders ---
    for start, end in ladders.items():
        x1, y1 = get_coords(start)
        x2, y2 = get_coords(end)
        pygame.draw.line(screen, GREEN, (x1, y1), (x2, y2), 6)
        # small rungs
        steps = 6
        for i in range(steps + 1):
            rx = x1 + (x2 - x1) * i / steps
            ry = y1 + (y2 - y1) * i / steps
            pygame.draw.line(screen, GREEN, (rx - 10, ry), (rx + 10, ry), 3)

    # --- Draw Snakes ---
    for head, tail in snakes.items():
        x1, y1 = get_coords(head)
        x2, y2 = get_coords(tail)
        pygame.draw.line(screen, RED, (x1, y1), (x2, y2), 6)
        pygame.draw.circle(screen, RED, (x1, y1), 12)   # snake head
        pygame.draw.circle(screen, BLACK, (x2, y2), 8)  # snake tail

    # --- Draw Players ---
    offset = 0
    for player, pos in player_pos.items():
        x, y = get_coords(pos)
        pygame.draw.circle(screen, colors[player], (x + offset, y), 15)
        offset += 20

    # --- Draw Dice ---
    dice_img = dice_imgs[last_roll - 1]
    screen.blit(dice_img, (WIDTH//2 - 40, WIDTH + 10))

    # --- Winner or Gameplay Info ---
    if winner:
        text = font.render(f"{winner} Wins! (R = Restart, Q = Quit)", True, GREEN)
        screen.blit(text, (WIDTH//2 - 200, WIDTH + 30))
    else:
        # Current player's turn
        turn_text = font.render(f"{players[turn]}'s Turn", True, BLACK)
        screen.blit(turn_text, (20, WIDTH + 20))

        # Roll instruction
        roll_text = font.render("Press SPACE to Roll the Dice", True, BLACK)
        screen.blit(roll_text, (20, WIDTH + 50))

        # Regenerate / Locked status
        if not board_locked:
            regen_text = font.render("Press B to Regenerate Board", True, GREEN)
            screen.blit(regen_text, (20, WIDTH + 80))
        else:
            locked_text = font.render("Board Locked", True, RED)
            screen.blit(locked_text, (20, WIDTH + 80))

    pygame.display.flip()


def draw_start_menu():
    screen.fill(WHITE)
    title = font.render("Snakes & Ladders", True, BLACK)
    screen.blit(title, (WIDTH//2 - 120, HEIGHT//2 - 100))

    text1 = font.render("Press 2 for 2 Players", True, BLUE)
    text2 = font.render("Press 3 for 3 Players", True, RED)
    text3 = font.render("Press 4 for 4 Players", True, PURPLE)

    screen.blit(text1, (WIDTH//2 - 140, HEIGHT//2 - 20))
    screen.blit(text2, (WIDTH//2 - 140, HEIGHT//2 + 30))
    screen.blit(text3, (WIDTH//2 - 140, HEIGHT//2 + 80))

    pygame.display.flip()


# ----------------------------------
# Main Loop
# ----------------------------------
running = True
board_locked = False

for s in [1,2,3,9,10,11,30,31,50,51,70,71,90,91]:
    print(s, get_coords(s))
    
while running:
    if not game_started:
        draw_start_menu()
    else:
        draw_game()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif not game_started:  # --- START MENU ---
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_2, pygame.K_3, pygame.K_4]:
                    num_players = int(event.unicode)
                    player_pos = {f"Player {i+1}": 0 for i in range(num_players)}
                    players = list(player_pos.keys())
                    colors = {"Player 1": RED, "Player 2": BLUE, "Player 3": GREEN, "Player 4": PURPLE}
                    turn = 0
                    winner = None
                    game_started = True
                    board_locked = False
                    snakes, ladders = generate_board()

        elif winner:  # --- AFTER WIN ---
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game_started = False  # Back to menu
                elif event.key == pygame.K_q:
                    running = False

        else:  # --- GAMEPLAY ---
            if event.type == pygame.KEYDOWN:
                # Regenerate board ONLY before first move and not while shaking
                if event.key == REGEN_KEY and not board_locked and not rolling:
                    snakes, ladders = generate_board()
                    print("Board regenerated:", snakes, ladders)

                # Start dice animation ONLY on SPACE
                elif event.key == ROLL_KEY and not rolling:
                    rolling = True

            elif event.type == pygame.KEYUP:
                # Finish roll ONLY when SPACE is released
                if event.key == ROLL_KEY and rolling:
                    rolling = False
                    board_locked = True  # first real move locks the board
                    current_player = players[turn]
                    roll = roll_dice()
                    last_roll = roll
                    move_player(current_player, roll)

                    # Check win
                    if player_pos[current_player] == 100:
                        winner = current_player
                    else:
                        # Only switch turn if dice != 6
                        if last_roll != 6:
                            turn = (turn + 1) % num_players

                    
    # Dice animation during hold
    if rolling and not winner and game_started:
        last_roll = random.randint(1, 6)
        pygame.time.delay(100)

pygame.quit()
sys.exit()
