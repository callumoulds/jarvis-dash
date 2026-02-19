import pygame
import pymunk
import pymunk.pygame_util
from random import randint
import sys
import os

# Init Pygame
pygame.init()
WIDTH, HEIGHT = 1920, 1080  # High-res for demanding
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jarvis Dash")
clock = pygame.time.Clock()
FPS = 240  # High FPS to push hardware

# Pymunk Space
space = pymunk.Space()
space.gravity = (0, 900)  # Physics gravity
draw_options = pymunk.pygame_util.DrawOptions(screen)

# Colors/Themes
BG_COLOR = (20, 20, 30)  # Dark AI theme
CUBE_COLOR = (0, 162, 255)  # Sky Blue (Coventry)
OBSTACLE_COLOR = (255, 0, 0)  # Red spikes

# Player
player_body = pymunk.Body(1, 100)
player_body.position = 100, HEIGHT // 2
player_shape = pymunk.Poly.create_box(player_body, (50, 50))
space.add(player_body, player_shape)
player_speed = 600  # Auto-run

# Ground
ground_body = pymunk.Body(body_type=pymunk.Body.STATIC)
ground_body.position = 0, HEIGHT - 20
ground_shape = pymunk.Segment(ground_body, (0, 0), (WIDTH*10, 0), 10)  # Long ground
space.add(ground_body, ground_shape)

# Music (add your track in assets/)
if os.path.exists('assets/track.mp3'):
    pygame.mixer.music.load('assets/track.mp3')
    pygame.mixer.music.play(-1)

# Particles for demanding effects
particles = []

def create_particles(x, y, count=1000):  # High count for GPU load
    for _ in range(count):
        p = [x, y, randint(-10, 10), randint(-20, 0), randint(0, 255), randint(0, 255), randint(0, 255)]
        particles.append(p)

# Levels
levels = {
    "Sky Blue Sprint": [(800, HEIGHT-70, 50, 50), (1200, HEIGHT-100, 30, 80)],
    "F1 Circuit Rush": [(600, HEIGHT-50, 40, 40), (900, HEIGHT-150, 60, 120), (1300, HEIGHT-80, 50, 60)],
    "VPS Vault": [(700, HEIGHT-90, 70, 70), (1100, HEIGHT-120, 50, 90), (1500, HEIGHT-60, 40, 50)]
}
current_level = "Sky Blue Sprint"
obstacles = []

def load_level(level):
    global obstacles
    obstacles = []
    for o in levels[level]:
        body = pymunk.Body(1, 100)
        body.position = o[0], o[1]
        shape = pymunk.Poly.create_box(body, (o[2], o[3]))
        space.add(body, shape)
        obstacles.append(body)

load_level(current_level)

# High-score
high_score = 0
score = 0

# Game Loop
running = True
gravity_flipped = False
max_effects = '--max-effects' in sys.argv  # Flag for demanding mode
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player_body.velocity = (player_speed, -1200 if gravity_flipped else -800)  # Jump
            if event.key == pygame.K_DOWN:
                gravity_flipped = not gravity_flipped
                space.gravity = (0, -900 if gravity_flipped else 900)
            if event.key == pygame.K_r:
                load_level(current_level)
                player_body.position = 100, HEIGHT // 2
                score = 0

    # Update physics
    space.step(1/FPS)
    player_body.velocity = (player_speed, player_body.velocity.y)  # Auto-run

    # Collision/Death
    if player_body.position.y > HEIGHT or player_body.position.y < 0:
        create_particles(player_body.position.x, player_body.position.y, 5000 if max_effects else 1000)
        load_level(current_level)
        player_body.position = 100, HEIGHT // 2
        score = 0

    # Score
    score += 1
    if score > high_score:
        high_score = score

    # Draw
    screen.fill(BG_COLOR)
    for o in obstacles:
        pymunk.pygame_util.draw(screen, o.shapes[0])
    pymunk.pygame_util.draw(screen, player_shape)
    for p in particles[:]:
        p[1] += p[3]
        p[0] += p[2]
        p[3] += 1
        if p[1] > HEIGHT:
            particles.remove(p)
        else:
            pygame.draw.circle(screen, (p[4], p[5], p[6]), (int(p[0]), int(p[1])), 3)

    # HUD
    font = pygame.font.SysFont('Arial', 30)
    screen.blit(font.render(f"Score: {score} High: {high_score}", True, (255,255,255)), (10,10))
    screen.blit(font.render(f"Level: {current_level}", True, (255,255,255)), (10,50))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()