import pygame, random, sys, os
from pygame.locals import *

# -------------------- Initialization --------------------
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 1000, 800
CELL_SIZE = 40
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("SNAKE REMIX")
clock = pygame.time.Clock()

# -------------------- PORTABLE PATHS --------------------
# This finds the folder where the script is actually sitting
base_path = os.path.dirname(os.path.abspath(__file__))

# Since all your files are in the same folder now, we point all paths here
sprites_path = base_path
music_path = base_path
sfx_path = base_path

# -------------------- Load Sprites --------------------
def load_and_scale(file, size=(CELL_SIZE, CELL_SIZE)):
    path = os.path.join(sprites_path, file)
    if not os.path.exists(path):
        print(f"Warning: Missing file {file} at {path}")
        return pygame.Surface(size) # Return blank box if file is missing
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(img, size)

# Sprites (Filenames updated to match your 'ls' output exactly)
snake_img = load_and_scale("snake_body.jpeg")
apple_img = load_and_scale("apple.png")
poison_img = load_and_scale("poisonous.png.webp.png")
super_img = load_and_scale("super.png.webp")
bomb_img = load_and_scale("bomb.png")
kaboom_img = load_and_scale("kaboom.png")
wall_img = load_and_scale("wall.jpeg")
bg_img = pygame.transform.scale(load_and_scale("grass_background.jpg", (SCREEN_WIDTH, SCREEN_HEIGHT)), (SCREEN_WIDTH, SCREEN_HEIGHT))
menu_img = pygame.transform.scale(load_and_scale("snakemenu.png", (SCREEN_WIDTH, SCREEN_HEIGHT)), (SCREEN_WIDTH, SCREEN_HEIGHT))
gameover_img = load_and_scale("gameover.png", (SCREEN_WIDTH, SCREEN_HEIGHT))
win_img = load_and_scale("you_win.jpg.webp", (SCREEN_WIDTH, SCREEN_HEIGHT))

# -------------------- Music & SFX --------------------
# Filenames updated for Case-Sensitivity (Eat.mp3, etc)
menu_music = os.path.join(music_path, "MenuTheme.mp3")
game_music = os.path.join(music_path, "GameTheme.mp3")
gameover_music = os.path.join(music_path, "GAMEOVER.mp3")
win_music = os.path.join(music_path, "YOUWIN.mp3")

# SFX loading with safety checks
def load_sfx(file):
    path = os.path.join(sfx_path, file)
    if os.path.exists(path):
        return pygame.mixer.Sound(path)
    print(f"Warning: SFX {file} not found.")
    return None

eat_sfx = load_sfx("Eat.mp3")
explosion_sfx = load_sfx("Explosion.mp3")

# -------------------- Fonts --------------------
font_small = pygame.font.SysFont("Arial", 28)
font_large = pygame.font.SysFont("Arial", 60)

# -------------------- Game variables --------------------
snake = [[CELL_SIZE * 5, CELL_SIZE * 5]]
snake_dir = 'RIGHT'
grow = 0
snake_speed = 10
normal_speed = 10
score = 0
poison_count = 0
game_state = "MENU"
time_start = None
game_over_time = None
GAME_DURATION = 300

difficulty = "Medium"
aesthetic = "8bit"
volume_level = 1.0

def random_pos():
    return [random.randrange(1, (SCREEN_WIDTH // CELL_SIZE) - 1) * CELL_SIZE,
            random.randrange(1, (SCREEN_HEIGHT // CELL_SIZE) - 1) * CELL_SIZE]

apple_pos = random_pos()
poison_pos = None
super_pos = None
bomb_pos = None
bomb_spawn_time = None

# -------------------- Functions --------------------
def draw_snake():
    for pos in snake:
        if aesthetic == "8bit":
            pygame.draw.rect(screen, (0, 0, 0), (pos[0] - 1, pos[1] - 1, CELL_SIZE + 2, CELL_SIZE + 2))
            screen.blit(snake_img, pos)
        else:
            pygame.draw.rect(screen, (0, 255, 0), (pos[0], pos[1], CELL_SIZE, CELL_SIZE))

def draw_walls():
    for x in range(0, SCREEN_WIDTH, CELL_SIZE):
        if aesthetic == "8bit": 
            screen.blit(wall_img, (x, 0))
            screen.blit(wall_img, (x, SCREEN_HEIGHT - CELL_SIZE))
        else: 
            pygame.draw.rect(screen, (255, 255, 255), (x, 0, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(screen, (255, 255, 255), (x, SCREEN_HEIGHT - CELL_SIZE, CELL_SIZE, CELL_SIZE))
    for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
        if aesthetic == "8bit": 
            screen.blit(wall_img, (0, y))
            screen.blit(wall_img, (SCREEN_WIDTH - CELL_SIZE, y))
        else: 
            pygame.draw.rect(screen, (255, 255, 255), (0, y, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(screen, (255, 255, 255), (SCREEN_WIDTH - CELL_SIZE, y, CELL_SIZE, CELL_SIZE))

def move_snake():
    global grow, snake
    x, y = snake[0]
    if snake_dir == 'UP': y -= CELL_SIZE
    elif snake_dir == 'DOWN': y += CELL_SIZE
    elif snake_dir == 'LEFT': x -= CELL_SIZE
    elif snake_dir == 'RIGHT': x += CELL_SIZE
    snake.insert(0, [x, y])
    if grow > 0: grow -= 1
    else: snake.pop()

def check_collisions():
    global game_state, game_over_time
    head = snake[0]
    if head[0] < CELL_SIZE or head[0] >= SCREEN_WIDTH - CELL_SIZE or head[1] < CELL_SIZE or head[1] >= SCREEN_HEIGHT - CELL_SIZE:
        trigger_game_over()
    if head in snake[1:]:
        trigger_game_over()

def trigger_game_over():
    global game_state, game_over_time
    game_state = "GAMEOVER"
    if os.path.exists(gameover_music):
        pygame.mixer.music.load(gameover_music)
        pygame.mixer.music.play()
    game_over_time = pygame.time.get_ticks()

def spawn_items():
    global poison_pos, super_pos, bomb_pos, bomb_spawn_time
    if poison_pos is None and random.random() < 0.01: poison_pos = random_pos()
    if super_pos is None and random.random() < 0.005: super_pos = random_pos()
    if bomb_pos is None and random.random() < 0.005: 
        bomb_pos = random_pos()
        bomb_spawn_time = pygame.time.get_ticks()

def check_item_collisions():
    global apple_pos, score, grow, poison_pos, poison_count, super_pos, snake, bomb_pos, game_state, game_over_time
    head = snake[0]
    if head == apple_pos: 
        if eat_sfx: eat_sfx.play()
        score += 1; grow += 1; apple_pos = random_pos()
    if poison_pos and head == poison_pos: 
        poison_count += 1; grow = max(0, grow - 2); poison_pos = None
    if super_pos and head == super_pos: 
        score += 2; grow += 2; super_pos = None
    if bomb_pos and head == bomb_pos: 
        if explosion_sfx: explosion_sfx.play()
        trigger_game_over()

def check_bomb_timer():
    global bomb_pos
    if bomb_pos and bomb_spawn_time:
        if pygame.time.get_ticks() - bomb_spawn_time > 10000:
            if explosion_sfx: explosion_sfx.play()
            bomb_pos = None

def draw_items():
    if aesthetic == "8bit":
        screen.blit(apple_img, apple_pos)
        if poison_pos: screen.blit(poison_img, poison_pos)
        if super_pos: screen.blit(super_img, super_pos)
        if bomb_pos: screen.blit(bomb_img, bomb_pos)
    else:
        pygame.draw.rect(screen, (255, 0, 0), (*apple_pos, CELL_SIZE, CELL_SIZE))
        if poison_pos: pygame.draw.rect(screen, (128, 0, 128), (*poison_pos, CELL_SIZE, CELL_SIZE))
        if super_pos: pygame.draw.rect(screen, (0, 0, 255), (*super_pos, CELL_SIZE, CELL_SIZE))
        if bomb_pos: pygame.draw.rect(screen, (255, 255, 0), (*bomb_pos, CELL_SIZE, CELL_SIZE))

def draw_hud():
    elapsed = (pygame.time.get_ticks() // 1000) - time_start
    remaining = max(0, GAME_DURATION - elapsed)
    m, s = divmod(remaining, 60)
    color = (255, 255, 255) if aesthetic == "8bit" else (0, 0, 0)
    screen.blit(font_small.render(f"Time: {m:02}:{s:02}", True, color), (20, 20))
    screen.blit(font_small.render(f"Score: {score}", True, color), (SCREEN_WIDTH - 150, 20))
    if remaining <= 0: win_game()

def reset_game():
    global snake, snake_dir, grow, score, apple_pos, poison_pos, super_pos, bomb_pos, poison_count, time_start, snake_speed, normal_speed
    snake = [[CELL_SIZE * 5, CELL_SIZE * 5]]; snake_dir = 'RIGHT'; grow = 0; score = 0; apple_pos = random_pos()
    poison_pos = None; super_pos = None; bomb_pos = None; poison_count = 0
    time_start = pygame.time.get_ticks() // 1000
    if difficulty == "Easy": snake_speed = normal_speed = 7
    elif difficulty == "Medium": snake_speed = normal_speed = 10
    elif difficulty == "Hard": snake_speed = normal_speed = 13
    else: snake_speed = normal_speed = 16

def win_game():
    global game_state, game_over_time
    game_state = "WIN"
    if os.path.exists(win_music):
        pygame.mixer.music.load(win_music)
        pygame.mixer.music.play()
    game_over_time = pygame.time.get_ticks()

# -------------------- Menu Functions --------------------
def draw_menu():
    screen.blit(menu_img, (0, 0))
    mx, my = pygame.mouse.get_pos()
    play_btn = pygame.Rect(400, 300, 200, 60)
    settings_btn = pygame.Rect(400, 400, 200, 60)
    credits_btn = pygame.Rect(400, 500, 200, 60)
    quit_btn = pygame.Rect(400, 600, 200, 60)
    for btn, text in zip([play_btn, settings_btn, credits_btn, quit_btn], ["PLAY", "SETTINGS", "CREDITS", "QUIT"]):
        color = (50, 50, 50) if btn.collidepoint(mx, my) else (0, 0, 0)
        pygame.draw.rect(screen, color, btn)
        label = font_large.render(text, True, (255, 255, 255))
        screen.blit(label, (btn.x + (btn.width - label.get_width()) // 2, btn.y + (btn.height - label.get_height()) // 2))
    return play_btn, settings_btn, credits_btn, quit_btn

def draw_settings():
    screen.fill((50, 50, 50))
    mx, my = pygame.mouse.get_pos()
    diff_btns = [pygame.Rect(400, 200 + i * 70, 200, 60) for i in range(3)]
    aesthetic_btns = [pygame.Rect(400, 450, 200, 60), pygame.Rect(400, 550, 200, 60)]
    vol_inc = pygame.Rect(700, 650, 60, 60); vol_dec = pygame.Rect(230, 650, 60, 60)
    screen.blit(font_large.render("SETTINGS", True, (255, 255, 255)), (350, 50))
    for i, txt in enumerate(["Easy", "Medium", "Hard"]):
        color = (100, 100, 100) if diff_btns[i].collidepoint(mx, my) else (0, 0, 0)
        pygame.draw.rect(screen, color, diff_btns[i])
        screen.blit(font_small.render(txt, True, (255, 255, 255)), (diff_btns[i].x + 20, diff_btns[i].y + 10))
    for i, txt in enumerate(["8bit", "Classic"]):
        color = (100, 100, 100) if aesthetic_btns[i].collidepoint(mx, my) else (0, 0, 0)
        pygame.draw.rect(screen, color, aesthetic_btns[i])
        screen.blit(font_small.render(txt, True, (255, 255, 255)), (aesthetic_btns[i].x + 20, aesthetic_btns[i].y + 10))
    pygame.draw.rect(screen, (0, 0, 0), vol_inc)
    pygame.draw.rect(screen, (0, 0, 0), vol_dec)
    screen.blit(font_small.render("+", True, (255, 255, 255)), (vol_inc.x + 15, vol_inc.y + 10))
    screen.blit(font_small.render("-", True, (255, 255, 255)), (vol_dec.x + 20, vol_dec.y + 10))
    screen.blit(font_small.render("Press ESC to return", True, (255, 255, 255)), (350, 700))
    return diff_btns, aesthetic_btns, vol_inc, vol_dec

def draw_credits():
    screen.fill((50, 50, 50))
    lines = ["Created and coded by Lewis Overall", "Made in Pygame, coded in Python", "Check out Duck Run coming soon!"]
    for i, line in enumerate(lines):
        txt = font_large.render(line, True, (255, 255, 255))
        screen.blit(txt, (50, 100 + 70 * i))
    screen.blit(font_small.render("Press ESC to return", True, (255, 255, 255)), (350, 700))

# -------------------- Main Loop --------------------
if os.path.exists(menu_music):
    pygame.mixer.music.load(menu_music)
    pygame.mixer.music.play(-1)
    pygame.mixer.music.set_volume(volume_level)

running = True
while running:
    mx, my = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == QUIT: running = False
        elif event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                if game_state in ["GAME", "SETTINGS", "CREDITS"]:
                    game_state = "MENU"
                    if os.path.exists(menu_music):
                        pygame.mixer.music.load(menu_music)
                        pygame.mixer.music.play(-1)
            if event.key == K_f: screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
            if event.key == K_m: screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            if game_state == "GAME":
                if event.key == K_UP and snake_dir != "DOWN": snake_dir = "UP"
                if event.key == K_DOWN and snake_dir != "UP": snake_dir = "DOWN"
                if event.key == K_LEFT and snake_dir != "RIGHT": snake_dir = "LEFT"
                if event.key == K_RIGHT and snake_dir != "LEFT": snake_dir = "RIGHT"
        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            if game_state == "MENU":
                play_btn, settings_btn, credits_btn, quit_btn = draw_menu()
                if play_btn.collidepoint(mx, my): 
                    reset_game()
                    game_state = "GAME"
                    if os.path.exists(game_music):
                        pygame.mixer.music.load(game_music)
                        pygame.mixer.music.play(-1)
                elif settings_btn.collidepoint(mx, my): game_state = "SETTINGS"
                elif credits_btn.collidepoint(mx, my): game_state = "CREDITS"
                elif quit_btn.collidepoint(mx, my): running = False
            elif game_state == "SETTINGS":
                diff_btns, aesthetic_btns, vol_inc, vol_dec = draw_settings()
                for i, btn in enumerate(diff_btns):
                    if btn.collidepoint(mx, my): difficulty = ["Easy", "Medium", "Hard"][i]
                for i, btn in enumerate(aesthetic_btns):
                    if btn.collidepoint(mx, my): aesthetic = ["8bit", "Classic"][i]
                if vol_inc.collidepoint(mx, my): 
                    volume_level = min(1.0, volume_level + 0.1)
                    pygame.mixer.music.set_volume(volume_level)
                if vol_dec.collidepoint(mx, my): 
                    volume_level = max(0.0, volume_level - 0.1)
                    pygame.mixer.music.set_volume(volume_level)

    if game_state == "MENU": draw_menu()
    elif game_state == "GAME":
        screen.blit(bg_img, (0, 0)) if aesthetic == "8bit" else screen.fill((0, 0, 0))
        draw_walls(); spawn_items(); move_snake(); check_collisions(); check_item_collisions(); check_bomb_timer()
        draw_items(); draw_snake(); draw_hud()
    elif game_state == "GAMEOVER":
        screen.blit(gameover_img, (0, 0))
        if pygame.time.get_ticks() - game_over_time > 3000:
            game_state = "MENU"
            if os.path.exists(menu_music):
                pygame.mixer.music.load(menu_music)
                pygame.mixer.music.play(-1)
    elif game_state == "WIN":
        screen.blit(win_img, (0, 0))
        if pygame.time.get_ticks() - game_over_time > 3000:
            game_state = "MENU"
            if os.path.exists(menu_music):
                pygame.mixer.music.load(menu_music)
                pygame.mixer.music.play(-1)
    elif game_state == "SETTINGS": draw_settings()
    elif game_state == "CREDITS": draw_credits()

    pygame.display.update()
    clock.tick(snake_speed)

pygame.quit()
sys.exit()
