import pygame
import random
import os

pygame.init()

# Colors
background_color = (144, 175, 197)
white = (255, 255, 255)
blue_900 = (13, 71, 161)
gold = (255, 215, 0)

# Snake color options dictionary
snake_colors = {
    "Dark Brown": (101, 67, 33),
    "Olive Green": (122, 172, 33),
    "Dark Olive": (85, 107, 47),
    "Forest Green": (34, 139, 34),
    "Sienna": (160, 82, 45),
}
selected_color_name = "Dark Brown"
snake_color = snake_colors[selected_color_name]

# Screen setup
width, height = 750, 550
win = pygame.display.set_mode((width, height))
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()
fps = 15

# Fonts for text display
font = pygame.font.SysFont("comicsansms", 25)
big_font = pygame.font.SysFont("comicsansms", 40)

# Snake variables
snake_block = 20
snake_speed = 8
snake_body = []
snake_length = 3

# Fruit setup
fruit_size = 35
fruit_bounce_timer = 0
fruit_type = "normal"
power_fruit_timer = 0
speed_boost = False

# Load fruit images
fruit_filenames = ["apple.png", "banana.png", "cherry.png", "watermelon.png", "kiwi.png", "avocado.png"]
fruit_images = []
for filename in fruit_filenames:
    if os.path.exists(filename):
        img = pygame.image.load(filename)
        img = pygame.transform.scale(img, (fruit_size, fruit_size))
        fruit_images.append(img)

# Load intro background image if available
intro_bg = None
if os.path.exists("background.jpg"):
    intro_bg = pygame.image.load("background.jpg")
    intro_bg = pygame.transform.scale(intro_bg, (width, height))

# Load high score from file
highscore_file = "highscore.txt"
if os.path.exists(highscore_file):
    with open(highscore_file, "r") as file:
        high_score = int(file.read())
else:
    high_score = 0

# Helper function to check if a color is dark (for text contrast)
def is_dark(rgb):
    r, g, b = rgb
    return (r * 0.299 + g * 0.587 + b * 0.114) < 150

# Show intro screen

def show_intro():
    intro = True
    btn_width = 200
    btn_height = 50
    start_btn = pygame.Rect(width//2 - btn_width//2, height//2 - 80, btn_width, btn_height)
    settings_btn = pygame.Rect(width//2 - btn_width//2, height//2, btn_width, btn_height)
    quit_btn = pygame.Rect(width//2 - btn_width//2, height//2 + 80, btn_width, btn_height)

    while intro:
        if intro_bg:
            win.blit(intro_bg, (0, 0))
        else:
            win.fill(background_color)

        title = big_font.render("Welcome to Snake Game", True, blue_900)
        win.blit(title, (width // 2 - title.get_width() // 2, 50))

        mouse = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()[0]

        # Draw intro buttons
        pygame.draw.rect(win, (144, 238, 144), start_btn, border_radius=10)
        win.blit(font.render("Start Game", True, blue_900), (start_btn.x + 40, start_btn.y + 12))

        pygame.draw.rect(win, (173, 216, 230), settings_btn, border_radius=10)
        win.blit(font.render("Settings", True, blue_900), (settings_btn.x + 55, settings_btn.y + 12))

        pygame.draw.rect(win, (255, 99, 71), quit_btn, border_radius=10)
        win.blit(font.render("Quit", True, white), (quit_btn.x + 75, quit_btn.y + 12))

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
        if click:
            if start_btn.collidepoint(mouse): return "start"
            elif settings_btn.collidepoint(mouse): show_settings()
            elif quit_btn.collidepoint(mouse): pygame.quit(); exit()

# Show settings screen to choose snake color

def show_settings():
    global selected_color_name, snake_color
    in_settings = True
    btn_width = 220
    btn_height = 40
    spacing = 20
    title_margin = 100
    color_buttons = []

    # Create buttons for each color
    for idx, (name, color) in enumerate(snake_colors.items()):
        x = (width - btn_width) // 2
        y = title_margin + idx * (btn_height + spacing)
        rect = pygame.Rect(x, y, btn_width, btn_height)
        color_buttons.append((name, color, rect))

    back_btn = pygame.Rect(width - 110, height - 50, 90, 35)

    while in_settings:
        win.fill(background_color)
        title = big_font.render("Choose Snake Color", True, blue_900)
        win.blit(title, (width // 2 - title.get_width() // 2, 30))

        for name, color, rect in color_buttons:
            pygame.draw.rect(win, color, rect, border_radius=8)
            text_color = white if is_dark(color) else blue_900
            label = font.render(name, True, text_color)
            win.blit(label, (rect.x + (rect.width - label.get_width()) // 2, rect.y + 8))

        pygame.draw.rect(win, (200, 200, 200), back_btn, border_radius=8)
        win.blit(font.render("Back", True, blue_900), (back_btn.x + 20, back_btn.y + 5))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for name, color, rect in color_buttons:
                    if rect.collidepoint((mx, my)):
                        selected_color_name = name
                        snake_color = color
                if back_btn.collidepoint((mx, my)):
                    in_settings = False

# Randomly place a new fruit

def spawn_fruit():
    global current_fruit, fruit_x, fruit_y, fruit_type
    current_fruit = random.choice(fruit_images) if fruit_images else None
    fruit_x = random.randint(0, (width - fruit_size) // snake_block) * snake_block
    fruit_y = random.randint(0, (height - fruit_size) // snake_block) * snake_block
    fruit_type = "power" if random.random() < 0.2 else "normal"

# Draw background color

def draw_background():
    win.fill(background_color)

# Draw the snake with animation

def draw_snake():
    for i, (sx, sy) in enumerate(snake_body):
        offset = 2 * ((i + pygame.time.get_ticks() // 100) % 2) - 1 if i < len(snake_body) - 1 else 0
        pygame.draw.rect(win, snake_color, (sx + offset, sy, snake_block, snake_block), border_radius=10)
    if snake_body:
        hx, hy = snake_body[-1]
        pygame.draw.circle(win, white, (hx + 5, hy + 5), 3)
        pygame.draw.circle(win, white, (hx + 5, hy + 15), 3)
        pygame.draw.circle(win, blue_900, (hx + 5, hy + 5), 1)
        pygame.draw.circle(win, blue_900, (hx + 5, hy + 15), 1)

# Draw fruit with bounce animation

def draw_fruit():
    bounce = -3 if fruit_bounce_timer % 2 == 0 else 3 if fruit_bounce_timer > 0 else 0
    if fruit_type == "power":
        pygame.draw.circle(win, gold, (fruit_x + fruit_size // 2, fruit_y + fruit_size // 2 + bounce), fruit_size // 2 + 4)
    if current_fruit:
        win.blit(current_fruit, (fruit_x, fruit_y + bounce))
    else:
        pygame.draw.rect(win, (0, 255, 0), (fruit_x, fruit_y + bounce, fruit_size, fruit_size), border_radius=10)

# Display score at top left

def draw_score():
    score = font.render(f"Score: {max(0, snake_length - 3)}", True, blue_900)
    win.blit(score, [10, 10])
pygame.init()

# Colors
background_color = (144, 175, 197)
white = (255, 255, 255)
blue_900 = (13, 71, 161)
gold = (255, 215, 0)

# Snake color options dictionary
snake_colors = {
    "Dark Brown": (101, 67, 33),
    "Olive Green": (122, 172, 33),
    "Dark Olive": (85, 107, 47),
    "Forest Green": (34, 139, 34),
    "Sienna": (160, 82, 45),
}
selected_color_name = "Dark Brown"
snake_color = snake_colors[selected_color_name]

# Screen setup
width, height = 700, 500
win = pygame.display.set_mode((width, height))
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()
fps = 15
# Fonts for text display
font = pygame.font.SysFont("comicsansms", 25)
big_font = pygame.font.SysFont("comicsansms", 40)
# Snake variables
snake_block = 20
snake_speed = 8
snake_body = []
snake_length = 3
# Fruit setup
fruit_size = 35
fruit_bounce_timer = 0
fruit_type = "normal"
power_fruit_timer = 0
speed_boost = False

# Load fruit images
fruit_filenames = ["apple.png", "banana.png", "cherry.png", 
                   "watermelon.png", "kiwi.png", "avocado.png"]
fruit_images = []
for filename in fruit_filenames:
    if os.path.exists(filename):
        img = pygame.image.load(filename)
        img = pygame.transform.scale(img, (fruit_size, fruit_size))
        fruit_images.append(img)

# Load intro background image if available
intro_bg = None
if os.path.exists("background.jpg"):
    intro_bg = pygame.image.load("background.jpg")
    intro_bg = pygame.transform.scale(intro_bg, (width, height))

# Load high score from file
highscore_file = "highscore.txt"
if os.path.exists(highscore_file):
    with open(highscore_file, "r") as file:
        high_score = int(file.read())
else:
    high_score = 0

# Helper function to check if a color is dark (for text contrast)
def is_dark(rgb):
    r, g, b = rgb
    return (r * 0.299 + g * 0.587 + b * 0.114) < 150

# Show intro screen

def show_intro():
    intro = True
    btn_width = 200
    btn_height = 50
    start_btn = pygame.Rect(width//2 - btn_width//2, height//2 - 80, btn_width, btn_height)
    settings_btn = pygame.Rect(width//2 - btn_width//2, height//2, btn_width, btn_height)
    quit_btn = pygame.Rect(width//2 - btn_width//2, height//2 + 80, btn_width, btn_height)

    while intro:
        if intro_bg:
            win.blit(intro_bg, (0, 0))
        else:
            win.fill(background_color)

        title = big_font.render("Welcome to Snake Game", True, blue_900)
        win.blit(title, (width // 2 - title.get_width() // 2, 50))

        mouse = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()[0]

        # Draw intro buttons
        pygame.draw.rect(win, (144, 238, 144), start_btn, border_radius=10)
        win.blit(font.render("Start Game", True, blue_900), (start_btn.x + 40, start_btn.y + 12))

        pygame.draw.rect(win, (173, 216, 230), settings_btn, border_radius=10)
        win.blit(font.render("Settings", True, blue_900), (settings_btn.x + 55, settings_btn.y + 12))

        pygame.draw.rect(win, (255, 99, 71), quit_btn, border_radius=10)
        win.blit(font.render("Quit", True, white), (quit_btn.x + 75, quit_btn.y + 12))

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
        if click:
            if start_btn.collidepoint(mouse): return "start"
            elif settings_btn.collidepoint(mouse): show_settings()
            elif quit_btn.collidepoint(mouse): pygame.quit(); exit()

# Show settings screen to choose snake color

def show_settings():
    global selected_color_name, snake_color
    in_settings = True
    btn_width = 220
    btn_height = 40
    spacing = 20
    title_margin = 100
    color_buttons = []

    # Create buttons for each color
    for idx, (name, color) in enumerate(snake_colors.items()):
        x = (width - btn_width) // 2
        y = title_margin + idx * (btn_height + spacing)
        rect = pygame.Rect(x, y, btn_width, btn_height)
        color_buttons.append((name, color, rect))

    back_btn = pygame.Rect(width - 110, height - 50, 90, 35)

    while in_settings:
        win.fill(background_color)
        title = big_font.render("Choose Snake Color", True, blue_900)
        win.blit(title, (width // 2 - title.get_width() // 2, 30))

        for name, color, rect in color_buttons:
            pygame.draw.rect(win, color, rect, border_radius=8)
            text_color = white if is_dark(color) else blue_900
            label = font.render(name, True, text_color)
            win.blit(label, (rect.x + (rect.width - label.get_width()) // 2, rect.y + 8))

        pygame.draw.rect(win, (200, 200, 200), back_btn, border_radius=8)
        win.blit(font.render("Back", True, blue_900), (back_btn.x + 20, back_btn.y + 5))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for name, color, rect in color_buttons:
                    if rect.collidepoint((mx, my)):
                        selected_color_name = name
                        snake_color = color
                if back_btn.collidepoint((mx, my)):
                    in_settings = False

# Randomly place a new fruit

def spawn_fruit():
    global current_fruit, fruit_x, fruit_y, fruit_type
    current_fruit = random.choice(fruit_images) if fruit_images else None
    fruit_x = random.randint(0, (width - fruit_size) // snake_block) * snake_block
    fruit_y = random.randint(0, (height - fruit_size) // snake_block) * snake_block
    fruit_type = "power" if random.random() < 0.2 else "normal"

# Draw background color

def draw_background():
    win.fill(background_color)

# Draw the snake with animation

def draw_snake():
    for i, (sx, sy) in enumerate(snake_body):
        offset = 2 * ((i + pygame.time.get_ticks() // 100) % 2) - 1 if i < len(snake_body) - 1 else 0
        pygame.draw.rect(win, snake_color, (sx + offset, sy, snake_block, snake_block), border_radius=10)
    if snake_body:
        hx, hy = snake_body[-1]
        pygame.draw.circle(win, white, (hx + 5, hy + 5), 3)
        pygame.draw.circle(win, white, (hx + 5, hy + 15), 3)
        pygame.draw.circle(win, blue_900, (hx + 5, hy + 5), 1)
        pygame.draw.circle(win, blue_900, (hx + 5, hy + 15), 1)

# Draw fruit with bounce animation

def draw_fruit():
    bounce = -3 if fruit_bounce_timer % 2 == 0 else 3 if fruit_bounce_timer > 0 else 0
    if fruit_type == "power":
        pygame.draw.circle(win, gold, (fruit_x + fruit_size // 2, fruit_y + fruit_size // 2 + bounce), fruit_size // 2 + 4)
    if current_fruit:
        win.blit(current_fruit, (fruit_x, fruit_y + bounce))
    else:
        pygame.draw.rect(win, (0, 255, 0), (fruit_x, fruit_y + bounce, fruit_size, fruit_size), border_radius=10)

# Display score at top left

def draw_score():
    score = font.render(f"Score: {max(0, snake_length - 3)}", True, blue_900)
    win.blit(score, [10, 10])

# Draw game over screen with options

def draw_game_over_buttons():
    over_text = big_font.render("Game Over", True, blue_900)
    win.blit(over_text, (width // 2 - over_text.get_width() // 2, height // 2 - 220))
    score_val = max(0, snake_length - 3)
    final_high = max(score_val, high_score)
    win.blit(font.render(f"Your Score: {score_val}", True, blue_900), (width // 2 - 70, height // 2 - 150))
    win.blit(font.render(f"High Score: {final_high}", True, blue_900), (width // 2 - 75, height // 2 - 100))

    btn_w, btn_h, space, start_y = 180, 50, 20, height // 2 - 50
    buttons = [
        ("Play", (230, 230, 250), width // 2 - btn_w // 2, start_y),
        ("Settings", (100, 149, 237), width // 2 - btn_w // 2, start_y + btn_h + space),
        ("Quit", (220, 20, 60), width // 2 - btn_w // 2, start_y + 2 * (btn_h + space)),
    ]

    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()[0]

    for name, color, x, y in buttons:
        rect = pygame.Rect(x, y, btn_w, btn_h)
        pygame.draw.rect(win, color, rect, border_radius=10)
        win.blit(font.render(name, True, white if name != "Play" else blue_900), (x + 45, y + 12))
        if click and rect.collidepoint(mouse):
            if name == "Play": return "replay"
            elif name == "Settings": show_settings()
            elif name == "Quit": pygame.quit(); exit()
    return None

# ==== MAIN GAME LOOP ====
choice = show_intro()
x, y = width // 2, height // 2
dx, dy = snake_speed, 0
spawn_fruit()
paused = game_over = False
running = True

while running:
    clock.tick(fps + (3 if speed_boost else 0))
    draw_background()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_p] and not game_over:
        paused = not paused
        pygame.time.wait(200)

    if game_over:
        if draw_game_over_buttons() == "replay":
            snake_body.clear(); snake_length = 3
            x, y = width // 2, height // 2
            dx, dy = snake_speed, 0
            spawn_fruit(); speed_boost = False; game_over = False
        pygame.display.update(); continue

    if paused:
        pygame.display.update(); continue

    # Snake direction
    if keys[pygame.K_LEFT] and dx == 0: dx, dy = -snake_speed, 0
    elif keys[pygame.K_RIGHT] and dx == 0: dx, dy = snake_speed, 0
    elif keys[pygame.K_UP] and dy == 0: dx, dy = 0, -snake_speed
    elif keys[pygame.K_DOWN] and dy == 0: dx, dy = 0, snake_speed

    x += dx; y += dy
    snake_body.append((x, y))
    if len(snake_body) > snake_length: del snake_body[0]
    if (x, y) in snake_body[:-1] or x < 0 or x >= width or y < 0 or y >= height:
        game_over = True

    # Check collision with fruit
    if pygame.Rect(x, y, snake_block, snake_block).colliderect(pygame.Rect(fruit_x, fruit_y, fruit_size, fruit_size)):
        if fruit_type == "power":
            snake_length += random.choice([3, 5])
            speed_boost = True; power_fruit_timer = fps * 1
        else:
            snake_length += 1
        spawn_fruit(); fruit_bounce_timer = 6

    if fruit_bounce_timer > 0: fruit_bounce_timer -= 1
    if power_fruit_timer > 0: power_fruit_timer -= 1
    else: speed_boost = False

    draw_fruit(); draw_snake(); draw_score(); pygame.display.update()

# Save high score if beaten
score_val = max(0, snake_length - 3)
if score_val > high_score:
    with open(highscore_file, "w") as file:
        file.write(str(score_val))

pygame.quit()

# Draw game over screen with options

def draw_game_over_buttons():
    over_text = big_font.render("Game Over", True, blue_900)
    win.blit(over_text, (width // 9 - over_text.get_width() // 2, height // 2 - 220))

    score_val = max(0, snake_length - 3)
    final_high = max(score_val, high_score)
    win.blit(font.render(f"Your Score: {score_val}", True, blue_900), (width // 2 - 70, height // 2 - 125))
    win.blit(font.render(f"High Score: {final_high}", True, blue_900), (width // 2 - 75, height // 2 - 90))

    btn_w, btn_h, space, start_y = 180, 50, 20, height // 2 - 50
    buttons = [
        ("Play", (230, 230, 250), width // 2 - btn_w // 2, start_y),
        ("Settings", (100, 149, 237), width // 2 - btn_w // 2, start_y + btn_h + space),
        ("Quit", (220, 20, 60), width // 2 - btn_w // 2, start_y + 2 * (btn_h + space)),
    ]

    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()[0]

    for name, color, x, y in buttons:
        rect = pygame.Rect(x, y, btn_w, btn_h)
        pygame.draw.rect(win, color, rect, border_radius=10)
        win.blit(font.render(name, True, white if name != "Play" else blue_900), (x + 45, y + 12))
        if click and rect.collidepoint(mouse):
            if name == "Play": return "replay"
            elif name == "Settings": show_settings()
            elif name == "Quit": pygame.quit(); exit()
    return None

# ==== MAIN GAME LOOP ====
choice = show_intro()
x, y = width // 2, height // 2
dx, dy = snake_speed, 0
spawn_fruit()
paused = game_over = False
running = True

while running:
    clock.tick(fps + (3 if speed_boost else 0))
    draw_background()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_p] and not game_over:
        paused = not paused
        pygame.time.wait(200)

    if game_over:
        if draw_game_over_buttons() == "replay":
            snake_body.clear(); snake_length = 3
            x, y = width // 2, height // 2
            dx, dy = snake_speed, 0
            spawn_fruit(); speed_boost = False; game_over = False
        pygame.display.update(); continue

    if paused:
        pygame.display.update(); continue

    # Snake direction
    if keys[pygame.K_LEFT] and dx == 0: dx, dy = -snake_speed, 0
    elif keys[pygame.K_RIGHT] and dx == 0: dx, dy = snake_speed, 0
    elif keys[pygame.K_UP] and dy == 0: dx, dy = 0, -snake_speed
    elif keys[pygame.K_DOWN] and dy == 0: dx, dy = 0, snake_speed

    x += dx; y += dy
    snake_body.append((x, y))
    if len(snake_body) > snake_length: del snake_body[0]
    if (x, y) in snake_body[:-1] or x < 0 or x >= width or y < 0 or y >= height:
        game_over = True

    # Check collision with fruit
    if pygame.Rect(x, y, snake_block, snake_block).colliderect(pygame.Rect(fruit_x, fruit_y, fruit_size, fruit_size)):
        if fruit_type == "power":
            snake_length += random.choice([3, 5])
            speed_boost = True; power_fruit_timer = fps * 1
        else:
            snake_length += 1
        spawn_fruit(); fruit_bounce_timer = 6

    if fruit_bounce_timer > 0: fruit_bounce_timer -= 1
    if power_fruit_timer > 0: power_fruit_timer -= 1
    else: speed_boost = False

    draw_fruit(); draw_snake(); draw_score(); pygame.display.update()

# Save high score if beaten
score_val = max(0, snake_length - 3)
if score_val > high_score:
    with open(highscore_file, "w") as file:
        file.write(str(score_val))

pygame.quit()
