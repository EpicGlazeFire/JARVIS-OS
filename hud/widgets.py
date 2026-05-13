import pygame
import psutil
import datetime

from core.hud_stream import HUD_STREAM
from core.state import STATE
from core.config import load_config


CONFIG = load_config()

CYAN = (0, 255, 255)
GREEN = (0, 255, 120)
YELLOW = (255, 190, 0)
RED = (255, 60, 60)
WHITE = (230, 240, 255)
DIM = (40, 120, 130)
PANEL_BG = (0, 18, 24)


def state_color():
    mode = STATE.get_mode()

    if mode == "listening":
        return GREEN

    if mode == "thinking":
        return YELLOW

    if mode == "speaking":
        return CYAN

    if mode == "warning":
        return RED

    return CYAN


def draw_panel(surface, rect, title):
    x, y, w, h = rect

    pygame.draw.rect(
        surface,
        PANEL_BG,
        rect,
        border_radius=8
    )

    pygame.draw.rect(
        surface,
        CYAN,
        rect,
        width=2,
        border_radius=8
    )

    font = pygame.font.SysFont(
        "consolas",
        18,
        bold=True
    )

    text = font.render(
        title,
        True,
        CYAN
    )

    surface.blit(
        text,
        (x + 12, y + 8)
    )


def draw_status_panel(surface, x, y):
    panel = (x, y, 320, 155)

    draw_panel(
        surface,
        panel,
        "SYSTEM STATUS"
    )

    font = pygame.font.SysFont(
        "consolas",
        17
    )

    try:
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent

    except Exception:
        cpu = 0
        ram = 0

    mode = STATE.get_mode().upper()

    ai = "BUSY" if STATE.ai_busy else "READY"

    user_name = CONFIG.get(
        "user_name",
        "User"
    )

    lines = [
        f"USER: {user_name}",
        f"MODE: {mode}",
        f"AI: {ai}",
        f"CPU: {cpu}%",
        f"RAM: {ram}%"
    ]

    color = state_color()

    for i, line in enumerate(lines):
        rendered = font.render(
            line,
            True,
            color if i == 1 else WHITE
        )

        surface.blit(
            rendered,
            (x + 15, y + 42 + i * 22)
        )


def draw_ai_stream(surface, x, y, w, h):
    draw_panel(
        surface,
        (x, y, w, h),
        "AI STREAM"
    )

    lines = HUD_STREAM.get_lines()

    font = pygame.font.SysFont(
        "consolas",
        16
    )

    max_lines = 9

    visible = lines[-max_lines:]

    start_y = y + 42

    for i, line in enumerate(visible):

        if not line:
            continue

        if len(line) > 72:
            line = line[:72] + "..."

        rendered = font.render(
            line,
            True,
            GREEN
        )

        surface.blit(
            rendered,
            (x + 15, start_y + i * 22)
        )


def draw_controls(surface, x, y):
    draw_panel(
        surface,
        (x, y, 320, 165),
        "VOICE COMMANDS"
    )

    font = pygame.font.SysFont(
        "consolas",
        15
    )

    commands = [
        "Jarvis stop",
        "Jarvis what time is it",
        "Jarvis weather",
        "Jarvis open discord",
        "Jarvis volume up / down",
        "Jarvis remind me..."
    ]

    for i, cmd in enumerate(commands):
        rendered = font.render(
            "> " + cmd,
            True,
            WHITE
        )

        surface.blit(
            rendered,
            (x + 15, y + 42 + i * 20)
        )


def draw_clock(surface, x, y):
    draw_panel(
        surface,
        (x, y, 260, 95),
        "LOCAL TIME"
    )

    font = pygame.font.SysFont(
        "consolas",
        26,
        bold=True
    )

    small = pygame.font.SysFont(
        "consolas",
        15
    )

    now = datetime.datetime.now()

    time_text = now.strftime("%I:%M:%S %p")
    date_text = now.strftime("%B %d, %Y")

    rendered_time = font.render(
        time_text,
        True,
        CYAN
    )

    rendered_date = small.render(
        date_text,
        True,
        WHITE
    )

    surface.blit(
        rendered_time,
        (x + 16, y + 38)
    )

    surface.blit(
        rendered_date,
        (x + 18, y + 70)
    )


def draw_footer(surface, width, height):
    font = pygame.font.SysFont(
        "consolas",
        14
    )

    assistant_name = CONFIG.get(
        "assistant_name",
        "Jarvis"
    )

    text = f"{assistant_name.upper()} V3  |  LOCAL AI CORE  |  HUD LINK ACTIVE"

    rendered = font.render(
        text,
        True,
        DIM
    )

    surface.blit(
        rendered,
        (24, height - 32)
    )