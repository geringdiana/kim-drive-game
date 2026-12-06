import random
import pygame
from src.settings import (
    HEIGHT, WIDTH, ROAD_LEFT, ROAD_RIGHT,
    PASTEL_PINK, PASTEL_LAVENDER, PASTEL_MINT, HOT_PASTEL_PINK, WHITE,
    load_sprite
)

class ExhaustParticle:
    def __init__(self, x, y):
        self.x = x + random.uniform(-5, 5)
        self.y = y
        self.vx = random.uniform(-0.4, 0.4)
        self.vy = 4.5
        self.radius = random.randint(5, 8)
        self.alpha = 200
        self.color = random.choice([PASTEL_PINK, PASTEL_LAVENDER, PASTEL_MINT])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.radius += 0.2
        self.alpha -= 7

    def draw(self, surface):
        if self.alpha > 0:
            r = int(self.radius)
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, int(self.alpha)), (r, r), r)
            surface.blit(s, (self.x - r, self.y - r))

class NeonShot:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 6, y - 20, 12, 32)
        self.speed = 16

    def update(self):
        self.rect.y -= self.speed

    def draw(self, surface):
        glow = self.rect.inflate(12, 12)
        pygame.draw.rect(surface, HOT_PASTEL_PINK, glow, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=6)

class PlayerCar:
    def __init__(self):
        self.base_img = load_sprite("assets/images/kim_car.png", (105, 195))
        self.x = WIDTH // 2
        self.y = HEIGHT - 140
        self.angle = 0
        self.lives = 3
        self.max_lives = 5
        self.invuln_timer = 0.0
        self.shoot_cooldown = 0.0
        self.shots = []
        self.particles = []

    def update(self, dt, keys):
        move_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x = -8.5
            self.angle = 7
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x = 8.5
            self.angle = -7
        else:
            self.angle = 0

        self.x = max(ROAD_LEFT + 55, min(ROAD_RIGHT - 55, self.x + move_x))

        if self.invuln_timer > 0:
            self.invuln_timer -= dt
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= dt

        # Выхлоп из двух труб
        if random.random() < 0.8:
            self.particles.append(ExhaustParticle(self.x - 24, self.y + 88))
            self.particles.append(ExhaustParticle(self.x + 24, self.y + 88))

        for p in self.particles[:]:
            p.update()
            if p.alpha <= 0:
                self.particles.remove(p)

        for s in self.shots[:]:
            s.update()
            if s.rect.bottom < 0:
                self.shots.remove(s)

    def shoot(self, sound_mgr):
        if self.shoot_cooldown <= 0:
            self.shots.append(NeonShot(self.x, self.y - 95))
            self.shoot_cooldown = 0.26
            sound_mgr.play_shoot()

    def get_hitbox(self):
        rotated = pygame.transform.rotate(self.base_img, self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))
        return rect.inflate(-28, -32)

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)
        for s in self.shots:
            s.draw(surface)

        rotated = pygame.transform.rotate(self.base_img, self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))

        if self.invuln_timer <= 0 or int(self.invuln_timer * 10) % 2 == 0:
            surface.blit(rotated, rect)
