import pygame
from src.settings import WIDTH, HEIGHT, FPS
from src.sounds import SoundManager
from src.player import PlayerCar
from src.enemies import TrafficManager
from src.visual import VisualUI

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Kim Drive: Neon Sunset Gala")
        self.clock = pygame.time.Clock()

        self.sounds = SoundManager()
        self.ui = VisualUI()

        self.state = "MENU"
        self.show_help = False
        self.lose_reason = ""

        # Координаты кнопок под все карточки (включая центральную карточку проигрыша и паузу)
        self.buttons = {
            "start": pygame.Rect(140, 245, 350, 62),
            "help": pygame.Rect(140, 325, 350, 62),
            "exit": pygame.Rect(140, 405, 350, 62),
            # Пауза
            "pause_resume": pygame.Rect(WIDTH // 2 - 175, HEIGHT // 2 - 20, 350, 62),
            "pause_menu": pygame.Rect(WIDTH // 2 - 175, HEIGHT // 2 + 60, 350, 62),
            # Победа
            "restart": pygame.Rect(170, 340, 350, 64),
            "to_menu": pygame.Rect(170, 425, 350, 60),
            # Поражение (строго по центру экрана WIDTH // 2)
            "lose_restart": pygame.Rect(WIDTH // 2 - 175, 350, 350, 64),
            "lose_to_menu": pygame.Rect(WIDTH // 2 - 175, 435, 350, 60),
        }

        self.reset_race()

    def reset_race(self):
        self.player = PlayerCar()
        self.traffic = TrafficManager()
        self.total_scroll = 0.0
        self.elapsed_time = 0.0
        self.speed = 5.5          # Спокойный старт (~88 км/ч)
        self.score = 0
        self.target_score = 3000
        self.time_left = 45.0
        self.score_accum = 0.0

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == "MENU":
                        if self.buttons["start"].collidepoint(mouse_pos):
                            self.reset_race()
                            self.state = "PLAY"
                        elif self.buttons["help"].collidepoint(mouse_pos):
                            self.show_help = not self.show_help
                        elif self.buttons["exit"].collidepoint(mouse_pos):
                            running = False

                    elif self.state == "PLAY":
                        self.player.shoot(self.sounds)

                    elif self.state == "PAUSE":
                        if self.buttons["pause_resume"].collidepoint(mouse_pos):
                            self.state = "PLAY"
                        elif self.buttons["pause_menu"].collidepoint(mouse_pos):
                            self.state = "MENU"

                    elif self.state == "WIN":
                        if self.buttons["restart"].collidepoint(mouse_pos):
                            self.reset_race()
                            self.state = "PLAY"
                        elif self.buttons["to_menu"].collidepoint(mouse_pos):
                            self.state = "MENU"

                    elif self.state == "GAMEOVER":
                        if self.buttons["lose_restart"].collidepoint(mouse_pos):
                            self.reset_race()
                            self.state = "PLAY"
                        elif self.buttons["lose_to_menu"].collidepoint(mouse_pos):
                            self.state = "MENU"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "PLAY":
                            self.state = "PAUSE"
                        elif self.state == "PAUSE":
                            self.state = "PLAY"
                        else:
                            running = False
                    elif event.key == pygame.K_p and self.state in ("PLAY", "PAUSE"):
                        self.state = "PAUSE" if self.state == "PLAY" else "PLAY"
                    elif event.key == pygame.K_SPACE and self.state == "PLAY":
                        self.player.shoot(self.sounds)

            if self.state == "MENU":
                self.ui.draw_menu(self.screen, mouse_pos, self.show_help, self.buttons)

            elif self.state == "PLAY":
                self.update_play(dt)
                self.draw_play()

            elif self.state == "PAUSE":
                self.draw_play()
                self.ui.draw_pause(self.screen, mouse_pos, self.buttons)

            elif self.state == "WIN":
                self.ui.draw_win(self.screen, self.score, mouse_pos, self.buttons)

            elif self.state == "GAMEOVER":
                self.ui.draw_gameover(self.screen, self.lose_reason, self.score, mouse_pos, self.buttons)

            pygame.display.flip()

        pygame.quit()

    def update_play(self, dt):
        keys = pygame.key.get_pressed()
        self.player.update(dt, keys)

        # Плавное нарастание скорости (от 88 км/ч до 232 км/ч) и честный таймер
        self.elapsed_time += dt
        self.speed = min(14.5, 5.5 + self.elapsed_time * 0.22)
        self.total_scroll += self.speed
        self.time_left -= dt

        progress = min(1.0, self.elapsed_time / 40.0)

        self.score_accum += self.speed * dt * 2.8
        if self.score_accum >= 1.0:
            add = int(self.score_accum)
            self.score += add
            self.score_accum -= add

        self.traffic.update(dt, self.speed, progress)

        # Выстрелы по мотоциклисткам
        for s in self.player.shots[:]:
            for e in self.traffic.enemies[:]:
                if s.rect.colliderect(e["rect"]):
                    if s in self.player.shots:
                        self.player.shots.remove(s)
                    if e["kind"] == "bike":
                        self.traffic.spawn_explosion(e["rect"].centerx, e["rect"].centery)
                        self.traffic.enemies.remove(e)
                        self.score += 150
                        self.sounds.play_bonus()
                    break

        hitbox = self.player.get_hitbox()

        for e in self.traffic.enemies[:]:
            if hitbox.colliderect(e["rect"].inflate(-16, -16)) and self.player.invuln_timer <= 0:
                self.traffic.enemies.remove(e)
                self.player.lives -= 1
                self.player.invuln_timer = 1.5
                self.sounds.play_crash()

        for b in self.traffic.bonuses[:]:
            if hitbox.colliderect(b["rect"]):
                if b["kind"] == "heart":
                    self.player.lives = min(self.player.max_lives, self.player.lives + 1)
                    self.score += 100
                else:
                    self.time_left += 6.0
                    self.score += 200
                self.sounds.play_bonus()
                self.traffic.bonuses.remove(b)

        if self.score >= self.target_score:
            self.sounds.play_win()
            self.state = "WIN"
        elif self.player.lives <= 0:
            self.lose_reason = "Папарацци зажали на трассе!"
            self.sounds.play_lose()
            self.state = "GAMEOVER"
        elif self.time_left <= 0:
            self.lose_reason = "Время вышло, вход на бал закрыт!"
            self.sounds.play_lose()
            self.state = "GAMEOVER"

    def draw_play(self):
        self.ui.draw_scrolling_road(self.screen, self.total_scroll)
        self.traffic.draw(self.screen)
        self.player.draw(self.screen)
        self.ui.draw_hud(
            self.screen,
            self.player.lives,
            self.player.max_lives,
            self.time_left,
            self.score,
            self.target_score,
            self.speed
        )
