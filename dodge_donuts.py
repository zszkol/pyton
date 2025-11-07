"""
Dodge & Collect Donuts
A small single-file pygame minigame.

Controls:
  - Left/Right arrows or A/D to move
  - Esc or close window to quit
  - R to restart after game over

Requirements:
  pip install pygame

Goal:
  - Collect **good donuts** (blue) for points.
  - Avoid **bad donuts** (pink) — they end your run.

Save as donuts_duel.py and run: python donuts_duel.py
"""

import random
import sys
import math
import pygame

# ---------- Configuration ----------
WIDTH, HEIGHT = 600, 900
FPS = 60
PLAYER_WIDTH, PLAYER_HEIGHT = 60, 16
PLAYER_SPEED = 6
DONUT_MIN_SPEED = 2
DONUT_MAX_SPEED = 6
SPAWN_INTERVAL_MS = 700
SPAWN_ACCELERATION = 0.995
SPEED_ACCELERATION = 1.005
FONT_NAME = None
GOOD_DONUT_CHANCE = 0.35  # probability of spawning a good donut
# -----------------------------------

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Donut Duel: Dodge & Collect")
clock = pygame.time.Clock()
font = pygame.font.SysFont(FONT_NAME, 24)

class Player:
    def __init__(self):
        self.rect = pygame.Rect((WIDTH - PLAYER_WIDTH) // 2, HEIGHT - PLAYER_HEIGHT - 12, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.speed = PLAYER_SPEED

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

    def draw(self, surf):
        pygame.draw.rect(surf, (30, 144, 255), self.rect)
        pygame.draw.rect(surf, (180, 220, 255), (self.rect.x + 6, self.rect.y + 3, self.rect.width - 12, 4))

class Donut:
    def __init__(self, x, y, radius, speed, is_good):
        self.x = x
        self.y = y
        self.radius = radius
        self.speed = speed
        self.is_good = is_good
        self.spin = random.uniform(0, 360)
        self.spin_speed = random.uniform(-6, 6)

    def update(self):
        self.y += self.speed
        self.spin += self.spin_speed

    def draw(self, surf):
        color = (100, 200, 255) if self.is_good else (255, 182, 193)
        pygame.draw.circle(surf, color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, (30, 30, 30), (int(self.x), int(self.y)), max(4, self.radius // 3))
        for i in range(6):
            angle = math.radians((self.spin + i * 60) % 360)
            sx = int(self.x + math.cos(angle) * (self.radius * 0.6))
            sy = int(self.y + math.sin(angle) * (self.radius * 0.6))
            pygame.draw.line(surf, (255, 255, 255), (sx, sy), (sx + int(math.cos(angle) * 4), sy + int(math.sin(angle) * 4)), 2)

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)


def draw_text(surf, text, size, x, y, center=False):
    f = pygame.font.SysFont(FONT_NAME, size)
    r = f.render(text, True, (240, 240, 240))
    if center:
        surf.blit(r, r.get_rect(center=(x, y)))
    else:
        surf.blit(r, (x, y))


def game_loop():
    player = Player()
    donuts = []
    last_spawn = pygame.time.get_ticks()
    spawn_interval = SPAWN_INTERVAL_MS
    last_difficulty_tick = pygame.time.get_ticks()
    score = 0
    running = True
    game_over = False

    while running:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if game_over and event.key == pygame.K_r:
                    return

        keys = pygame.key.get_pressed()
        if not game_over:
            player.update(keys)

            now = pygame.time.get_ticks()
            if now - last_spawn >= spawn_interval:
                last_spawn = now
                r = random.randint(12, 26)
                x = random.randint(r, WIDTH - r)
                speed = random.uniform(DONUT_MIN_SPEED, DONUT_MAX_SPEED)
                is_good = random.random() < GOOD_DONUT_CHANCE
                donuts.append(Donut(x, -r * 2, r, speed, is_good))

            if now - last_difficulty_tick >= 5000:
                last_difficulty_tick = now
                spawn_interval = max(120, int(spawn_interval * SPAWN_ACCELERATION))
                for d in donuts:
                    d.speed *= SPEED_ACCELERATION

            for d in donuts:
                d.update()

            p_rect = player.rect
            new_donuts = []
            for d in donuts:
                if d.y - d.radius > HEIGHT:
                    continue
                if p_rect.colliderect(d.get_rect()):
                    if d.is_good:
                        score += 1
                    else:
                        game_over = True
                        break
                else:
                    new_donuts.append(d)
            donuts = new_donuts

        screen.fill((34, 34, 34))
        draw_text(screen, f"Score: {score}", 24, 8, 8)
        draw_text(screen, "Blue = Collect | Pink = Avoid | R = Restart | Esc = Quit", 18, WIDTH // 2, 10, center=True)

        player.draw(screen)
        for d in donuts:
            d.draw(screen)

        if game_over:
            draw_text(screen, "GAME OVER", 64, WIDTH // 2, HEIGHT // 2 - 20, center=True)
            draw_text(screen, f"Final score: {score}", 28, WIDTH // 2, HEIGHT // 2 + 30, center=True)
            draw_text(screen, "Press R to restart or Esc to quit", 20, WIDTH // 2, HEIGHT // 2 + 70, center=True)

        pygame.display.flip()


def main():
    while True:
        game_loop()

if __name__ == '__main__':
    main()
