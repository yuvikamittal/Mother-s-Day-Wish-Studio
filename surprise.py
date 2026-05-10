import pygame
import math
import random
import time

pygame.init()

# ---------------- FULLSCREEN ----------------
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = pygame.display.get_surface().get_size()
pygame.display.set_caption("Surprise for MOM 💖")
clock = pygame.time.Clock()

PINK = (255, 182, 193)
WHITE = (255, 255, 255)

# ---------------- HEART DRAW FUNCTION ----------------
def draw_heart(surface, color, position, size):
    points = []
    for i in range(0, 360, 2):
        angle = math.radians(i)
        x = size * 16 * math.sin(angle) ** 3
        y = -size * (13 * math.cos(angle)
                     - 5 * math.cos(2 * angle)
                     - 2 * math.cos(3 * angle)
                     - math.cos(4 * angle))
        points.append((position[0] + x, position[1] + y))
    pygame.draw.polygon(surface, color, points)

# ---------------- FALLING FLOWERS ----------------
flowers = []
for _ in range(35):
    flowers.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(2, 5)
    ])

# ---------------- FONTS ----------------
font1 = pygame.font.SysFont("arial", 50, bold=True)
font2 = pygame.font.SysFont("arial", 40, bold=True)

# ---------------- TIMER ----------------
start_time = time.time()

running = True
t = 0

while running:
    screen.fill(WHITE)

    # ---------------- EVENTS ----------------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    # ---------------- HEART ANIMATION ----------------
    t += clock.get_time() / 1000
    radius = 25 + 10 * math.sin(t * 2)

    draw_heart(screen, PINK, (WIDTH // 2, HEIGHT // 2), int(radius))

    # ---------------- FALLING FLOWERS ----------------
    for f in flowers:
        f[1] += f[2]
        pygame.draw.circle(screen, PINK, (f[0], int(f[1])), 5)

        if f[1] > HEIGHT:
            f[0] = random.randint(0, WIDTH)
            f[1] = 0

    # ---------------- CENTER TEXT ----------------
    text1 = font1.render("HAPPY MOTHER'S DAY", True, (255, 105, 180))
    text2 = font2.render("MOM 💖", True, (255, 182, 193))

    rect1 = text1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 120))
    rect2 = text2.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60))

    screen.blit(text1, rect1)
    screen.blit(text2, rect2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()