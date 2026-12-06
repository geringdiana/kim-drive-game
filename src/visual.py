import math
import pygame
from src.settings import (
    WIDTH, HEIGHT,
    PASTEL_PINK, HOT_PASTEL_PINK, PASTEL_LAVENDER, PASTEL_MINT, PASTEL_GOLD,
    DARK_VIOLET, WHITE,
    FONT_SCRIPT_TITLE, FONT_SCRIPT_SUB, FONT_BIG, FONT_MED, FONT_SMALL,
    load_bg, load_portrait, load_sprite
)

class VisualUI:
    def __init__(self):
        self.road_img = load_bg("assets/images/road_bg.png")
        self.menu_bg = load_bg("assets/images/menu_bg.png")
        self.win_bg = load_bg("assets/images/win_bg.png")
        self.lose_bg = load_bg("assets/images/lose_bg.png")

        self.kim_menu = load_portrait("assets/images/kim_menu.png", 610)
        self.kim_win = load_portrait("assets/images/kim_win.png", 610)
        self.kim_lose = load_portrait("assets/images/kim_lose.png", 610)

        self.hud_heart = load_sprite("assets/images/bonus_heart.png", (32, 32))
        self.hud_ticket = load_sprite("assets/images/bonus_ticket.png", (42, 30))

    def draw_scrolling_road(self, surface, total_scroll):
        y = int(total_scroll) % HEIGHT
        surface.blit(self.road_img, (0, y - HEIGHT))
        surface.blit(self.road_img, (0, y))

    def draw_text_centered(self, surface, text, font, color, center_x, y, max_width=None):
        surf = font.render(text, True, color)
        if max_width and surf.get_width() > max_width:
            scale = max_width / float(surf.get_width())
            surf = pygame.transform.smoothscale(surf, (int(surf.get_width() * scale), int(surf.get_height() * scale)))
        shadow = font.render(text, True, DARK_VIOLET)
        if max_width and shadow.get_width() > max_width:
            shadow = pygame.transform.smoothscale(shadow, surf.get_size())
        rect = surf.get_rect(centerx=center_x, top=y)
        surface.blit(shadow, (rect.x + 2, rect.y + 2))
        surface.blit(surf, rect)

    def draw_button(self, surface, text, rect, mouse_pos, base_col=PASTEL_PINK, hover_col=HOT_PASTEL_PINK):
        is_hover = rect.collidepoint(mouse_pos)
        col = hover_col if is_hover else base_col
        pygame.draw.rect(surface, DARK_VIOLET, rect.inflate(6, 6), border_radius=18)
        pygame.draw.rect(surface, col, rect, border_radius=15)
        pygame.draw.rect(surface, WHITE, rect, width=2, border_radius=15)
        txt = FONT_MED.render(text, True, DARK_VIOLET)
        surface.blit(txt, txt.get_rect(center=rect.center))
        return is_hover
    def draw_glass_card(self, surface, rect, border_col, alpha=195):
        box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box, (36, 22, 56, alpha), (0, 0, rect.width, rect.height), border_radius=24)
        pygame.draw.rect(box, border_col, (0, 0, rect.width, rect.height), width=2, border_radius=24)
        surface.blit(box, rect.topleft)

    def draw_hud(self, surface, lives, max_lives, time_left, score, target_score, speed):
        self.draw_glass_card(surface, pygame.Rect(20, 20, 285, 115), PASTEL_PINK, 205)

        lbl_lives = FONT_SMALL.render("ЖИЗНИ:", True, PASTEL_PINK)
        surface.blit(lbl_lives, (35, 32))
        for i in range(max_lives):
            hx = 115 + i * 34
            if i < lives:
                surface.blit(self.hud_heart, (hx, 28))
            else:
                dim = self.hud_heart.copy()
                dim.set_alpha(55)
                surface.blit(dim, (hx, 28))

        surface.blit(self.hud_ticket, (35, 80))
        time_col = HOT_PASTEL_PINK if time_left <= 10 else PASTEL_GOLD
        time_txt = FONT_MED.render(f"ВРЕМЯ: {max(0, int(time_left))} сек", True, time_col)
        surface.blit(time_txt, (88, 82))

        self.draw_glass_card(surface, pygame.Rect(WIDTH - 310, 20, 290, 115), PASTEL_MINT, 205)
        score_txt = FONT_MED.render(f"ОЧКИ: {score} / {target_score}", True, PASTEL_MINT)
        surface.blit(score_txt, (WIDTH - 292, 32))

        kmh = int(speed * 16)
        spd_col = PASTEL_GOLD if kmh < 180 else HOT_PASTEL_PINK
        spd_txt = FONT_MED.render(f"СКОРОСТЬ: {kmh} км/ч", True, spd_col)
        surface.blit(spd_txt, (WIDTH - 292, 80))

    # === 1. ГЛАВНОЕ МЕНЮ ===
    def draw_menu(self, surface, mouse_pos, show_help, buttons):
        surface.blit(self.menu_bg, (0, 0))

        bob_y = int(math.sin(pygame.time.get_ticks() * 0.004) * 5)
        surface.blit(self.kim_menu, self.kim_menu.get_rect(bottomright=(WIDTH - 65, HEIGHT - 10 + bob_y)))

        card = pygame.Rect(65, 80, 500, 435)
        self.draw_glass_card(surface, card, PASTEL_PINK, 195)

        self.draw_text_centered(surface, "Kim Drive", FONT_SCRIPT_TITLE, PASTEL_PINK, card.centerx, 102, max_width=450)
        self.draw_text_centered(surface, "Neon Sunset Gala", FONT_SCRIPT_SUB, PASTEL_MINT, card.centerx, 178, max_width=450)

        self.draw_button(surface, "СТАРТ ГОНКИ", buttons["start"], mouse_pos)
        self.draw_button(surface, "ПРАВИЛА И УПРАВЛЕНИЕ", buttons["help"], mouse_pos, PASTEL_LAVENDER, PASTEL_MINT)
        self.draw_button(surface, "ВЫХОД", buttons["exit"], mouse_pos)

        if show_help:
            help_rect = pygame.Rect(65, 530, 525, 165)
            self.draw_glass_card(surface, help_rect, PASTEL_MINT, 230)
            lines = [
                ("Стрелки / A, D — рулить по трассе", WHITE),
                ("ПРОБЕЛ или ЛКМ — стрелять по папарацци (+150)", HOT_PASTEL_PINK),
                ("VIP-билет: +6 сек | Сердце: +1 жизнь | P: Пауза", PASTEL_GOLD),
                ("Цель: набрать 3000 очков до конца таймера!", PASTEL_MINT),
            ]
            for idx, (txt, col) in enumerate(lines):
                surface.blit(FONT_SMALL.render(txt, True, col), (85, 545 + idx * 36))

    # === ПАУЗА ===
    def draw_pause(self, surface, mouse_pos, buttons):
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((25, 14, 42, 130))
        surface.blit(dim, (0, 0))

        card = pygame.Rect(WIDTH // 2 - 240, HEIGHT // 2 - 170, 480, 340)
        self.draw_glass_card(surface, card, PASTEL_GOLD, 225)

        self.draw_text_centered(surface, "Пауза", FONT_SCRIPT_TITLE, PASTEL_GOLD, card.centerx, card.y + 25)
        self.draw_text_centered(surface, "Гонка приостановлена", FONT_SMALL, PASTEL_LAVENDER, card.centerx, card.y + 98)

        self.draw_button(surface, "ПРОДОЛЖИТЬ", buttons["pause_resume"], mouse_pos, PASTEL_MINT, PASTEL_GOLD)
        self.draw_button(surface, "ВЫЙТИ В ГЛАВНОЕ МЕНЮ", buttons["pause_menu"], mouse_pos, PASTEL_PINK, HOT_PASTEL_PINK)

    # === 2. ЭКРАН ПОБЕДЫ ===
    def draw_win(self, surface, score, mouse_pos, buttons):
        surface.blit(self.win_bg, (0, 0))
        surface.blit(self.kim_win, self.kim_win.get_rect(bottomright=(WIDTH - 65, HEIGHT - 10)))

        card = pygame.Rect(65, 110, 560, 430)
        self.draw_glass_card(surface, card, PASTEL_GOLD, 195)

        self.draw_text_centered(surface, "Ты на Гала-вечере!", FONT_SCRIPT_TITLE, PASTEL_GOLD, card.centerx, 132, max_width=510)
        self.draw_text_centered(surface, f"Итоговый счёт: {score}", FONT_BIG, PASTEL_PINK, card.centerx, 215, max_width=510)
        self.draw_text_centered(surface, "Папарацци позади, красная дорожка твоя!", FONT_SMALL, WHITE, card.centerx, 275, max_width=510)

        self.draw_button(surface, "НАЧАТЬ ЗАНОВО", buttons["restart"], mouse_pos, PASTEL_GOLD, PASTEL_PINK)
        self.draw_button(surface, "В ГЛАВНОЕ МЕНЮ", buttons["to_menu"], mouse_pos, PASTEL_LAVENDER, PASTEL_MINT)

    # === 3. ЭКРАН ПРОИГРЫША ===
    def draw_gameover(self, surface, reason, score, mouse_pos, buttons):
        surface.blit(self.lose_bg, (0, 0))

        surface.blit(self.kim_lose, self.kim_lose.get_rect(bottomleft=(25, HEIGHT - 10)))

        card = pygame.Rect(WIDTH // 2 - 260, 120, 520, 430)
        self.draw_glass_card(surface, card, HOT_PASTEL_PINK, 205)

        self.draw_text_centered(surface, "Опоздала на показ", FONT_SCRIPT_TITLE, HOT_PASTEL_PINK, card.centerx, 142, max_width=480)
        self.draw_text_centered(surface, reason, FONT_SCRIPT_SUB, PASTEL_LAVENDER, card.centerx, 225, max_width=480)
        self.draw_text_centered(surface, f"Набрано очков: {score}", FONT_MED, WHITE, card.centerx, 285, max_width=480)

        self.draw_button(surface, "НАЧАТЬ ЗАНОВО", buttons["lose_restart"], mouse_pos)
        self.draw_button(surface, "В ГЛАВНОЕ МЕНЮ", buttons["lose_to_menu"], mouse_pos, PASTEL_LAVENDER, PASTEL_MINT)


