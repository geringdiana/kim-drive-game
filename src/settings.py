import os
import pygame

pygame.init()

WIDTH, HEIGHT = 1280, 720
FPS = 60

ROAD_LEFT = 365
ROAD_RIGHT = 915

# Палитра (Неоновая пастель)
PASTEL_PINK = (255, 182, 219)
HOT_PASTEL_PINK = (255, 115, 185)
PASTEL_LAVENDER = (216, 191, 255)
PASTEL_MINT = (165, 255, 220)
PASTEL_GOLD = (255, 235, 145)
DARK_VIOLET = (36, 22, 56)
WHITE = (255, 255, 255)

# Журнальные / прописные шрифты
FONT_SCRIPT_TITLE = pygame.font.SysFont("segoe script,monotype corsiva,georgia", 50, bold=True, italic=True)
FONT_SCRIPT_SUB = pygame.font.SysFont("georgia,times new roman", 28, bold=True, italic=True)
FONT_BIG = pygame.font.SysFont("georgia,arial", 34, bold=True)
FONT_MED = pygame.font.SysFont("arial", 23, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 19)

def load_sprite(path, size=None, clean_white=True, rotate_deg=0):
    if not os.path.exists(path):
        surf = pygame.Surface(size or (80, 80), pygame.SRCALPHA)
        pygame.draw.rect(surf, HOT_PASTEL_PINK, surf.get_rect(), border_radius=15)
        return surf

    img = pygame.image.load(path).convert_alpha()
    if rotate_deg != 0:
        img = pygame.transform.rotate(img, rotate_deg)
    if size:
        img = pygame.transform.smoothscale(img, size)
    if clean_white:
        img.set_colorkey((255, 255, 255))
    return img

def load_bg(path, fallback="assets/images/road_bg.png"):
    target = path if os.path.exists(path) else fallback
    if not os.path.exists(target):
        surf = pygame.Surface((WIDTH, HEIGHT))
        surf.fill(DARK_VIOLET)
        return surf
    img = pygame.image.load(target).convert()
    return pygame.transform.smoothscale(img, (WIDTH, HEIGHT))


    img = pygame.image.load(target).convert()
    iw, ih = img.get_size()

    # Вычисляем масштаб так, чтобы закрыть весь экран без искажения пропорций
    scale = max(WIDTH / float(iw), HEIGHT / float(ih))
    new_w = int(iw * scale)
    new_h = int(ih * scale)
    scaled = pygame.transform.smoothscale(img, (new_w, new_h))

    # Вырезаем ровно центральную область 1280x720
    crop_x = (new_w - WIDTH) // 2
    crop_y = (new_h - HEIGHT) // 2
    final_surf = pygame.Surface((WIDTH, HEIGHT)).convert()
    final_surf.blit(scaled, (0, 0), (crop_x, crop_y, WIDTH, HEIGHT))
    return final_surf

def load_portrait(path, target_h=610):
    img = load_sprite(path, clean_white=True)
    ratio = target_h / float(img.get_height())
    new_w = int(img.get_width() * ratio)
    return pygame.transform.smoothscale(img, (new_w, target_h))


