import random
import pygame
from src.settings import (
    HEIGHT, ROAD_LEFT, ROAD_RIGHT,
    PASTEL_GOLD, HOT_PASTEL_PINK, PASTEL_MINT,
    load_sprite
)

class ExplosionParticle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-4.5, 4.5)
        self.vy = random.uniform(-4.5, 4.5)
        self.radius = random.randint(6, 10)
        self.alpha = 240
        self.color = random.choice([PASTEL_GOLD, HOT_PASTEL_PINK, PASTEL_MINT])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.alpha -= 11

    def draw(self, surface):
        if self.alpha > 0:
            r = int(self.radius)
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, int(self.alpha)), (r, r), r)
            surface.blit(s, (self.x - r, self.y - r))

class TrafficManager:
    def __init__(self):
        self.bike_img = load_sprite("assets/images/enemy_bike.png", (68, 140), rotate_deg=180)
        self.obs_img = load_sprite("assets/images/obstacle.png", (120, 52))
        self.heart_img = load_sprite("assets/images/bonus_heart.png", (48, 48))
        self.ticket_img = load_sprite("assets/images/bonus_ticket.png", (66, 46))

        # 3 чёткие полосы движения, чтобы препятствия не спавнились «куда попало»
        road_center = (ROAD_LEFT + ROAD_RIGHT) // 2
        self.lanes = [road_center - 165, road_center, road_center + 165]

        self.enemies = []
        self.bonuses = []
        self.explosions = []
        self.spawn_timer = 0.0
        self.bonus_timer = 0.0

    def _is_spot_free(self, test_rect):
        """Гарантирует безопасную дистанцию между объектами по вертикали и горизонтали."""
        padded = test_rect.inflate(35, 130)
        for e in self.enemies:
            if padded.colliderect(e["rect"]):
                return False
        for b in self.bonuses:
            if padded.colliderect(b["rect"]):
                return False
        return True

    def update(self, dt, road_speed, progress):
        """progress — от 0.0 (старт) до 1.0 (финал): плавно наращивает плотность потока."""
        self.spawn_timer += dt
        # В начале спавн каждые 1.45 сек, к концу гонки — каждые 0.65 сек
        spawn_interval = max(0.65, 1.45 - progress * 0.8)

        if self.spawn_timer >= spawn_interval:
            self.spawn_timer = 0.0
            # Чем выше прогресс, тем чаще можно встретить сразу 2 полосы занятыми (но 3-я всегда свободна!)
            num_to_spawn = 2 if (progress > 0.45 and random.random() < progress * 0.65) else 1
            chosen_lanes = random.sample(self.lanes, num_to_spawn)

            for lane_x in chosen_lanes:
                kind = random.choice(["bike", "bike", "obs"])
                img = self.bike_img if kind == "bike" else self.obs_img
                rect = img.get_rect(center=(lane_x, -90))
                if self._is_spot_free(rect):
                    extra_spd = (2.8 + progress * 1.5) if kind == "bike" else 0.0
                    self.enemies.append({
                        "kind": kind,
                        "img": img,
                        "rect": rect,
                        "extra_speed": extra_spd,
                        "y_float": float(rect.y)
                    })

        # Бонусы по полосам строго на свободных местах
        self.bonus_timer += dt
        if self.bonus_timer >= 2.2:
            self.bonus_timer = 0.0
            bkind = random.choice(["heart", "ticket", "ticket"])
            bimg = self.heart_img if bkind == "heart" else self.ticket_img

            shuffled_lanes = self.lanes[:]
            random.shuffle(shuffled_lanes)
            for bx in shuffled_lanes:
                brect = bimg.get_rect(center=(bx, -70))
                if self._is_spot_free(brect):
                    self.bonuses.append({
                        "kind": bkind,
                        "img": bimg,
                        "rect": brect,
                        "y_float": float(brect.y)
                    })
                    break

        for e in self.enemies[:]:
            e["y_float"] += road_speed + e["extra_speed"]
            e["rect"].y = int(e["y_float"])
            if e["rect"].top > HEIGHT + 60:
                self.enemies.remove(e)

        for b in self.bonuses[:]:
            b["y_float"] += road_speed
            b["rect"].y = int(b["y_float"])
            if b["rect"].top > HEIGHT + 60:
                self.bonuses.remove(b)

        for exp in self.explosions[:]:
            exp.update()
            if exp.alpha <= 0:
                self.explosions.remove(exp)

    def spawn_explosion(self, x, y):
        for _ in range(16):
            self.explosions.append(ExplosionParticle(x, y))

    def draw(self, surface):
        for b in self.bonuses:
            surface.blit(b["img"], b["rect"])
        for e in self.enemies:
            surface.blit(e["img"], e["rect"])
        for exp in self.explosions:
            exp.draw(surface)


