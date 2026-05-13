import pygame
import math

from hud.animations import smooth_pulse


CYAN = (0, 255, 255)
GREEN = (0, 255, 120)
YELLOW = (255, 190, 0)
RED = (255, 60, 60)
BLUE = (0, 140, 255)
WHITE = (230, 250, 255)


def get_state_color(state):
    state = str(state).lower()

    if state == "idle":
        return CYAN

    if state == "listening":
        return GREEN

    if state == "thinking":
        return YELLOW

    if state == "speaking":
        return BLUE

    if state == "warning":
        return RED

    return CYAN


def draw_orb(surface, x, y, state, tick):
    """
    Draws animated Jarvis center orb.
    """

    color = get_state_color(state)

    pulse = smooth_pulse(
        tick,
        speed=0.08,
        amount=10
    )

    base_radius = 75

    radius = int(base_radius + pulse)

    # Outer glow rings
    for i in range(5):
        pygame.draw.circle(
            surface,
            color,
            (x, y),
            radius + i * 18,
            1
        )

    # Main orb rings
    pygame.draw.circle(
        surface,
        color,
        (x, y),
        radius,
        3
    )

    pygame.draw.circle(
        surface,
        color,
        (x, y),
        int(radius * 0.65),
        2
    )

    pygame.draw.circle(
        surface,
        color,
        (x, y),
        int(radius * 0.35),
        2
    )

    # Rotating dots
    for i in range(10):
        angle = tick * 0.035 + i * (math.pi * 2 / 10)

        dx = math.cos(angle) * (radius + 30)
        dy = math.sin(angle) * (radius + 30)

        pygame.draw.circle(
            surface,
            color,
            (int(x + dx), int(y + dy)),
            4
        )

    # Inner rotating triangle lines
    for i in range(3):
        angle = tick * 0.025 + i * (math.pi * 2 / 3)

        x1 = x + math.cos(angle) * (radius * 0.5)
        y1 = y + math.sin(angle) * (radius * 0.5)

        x2 = x + math.cos(angle + 2.1) * (radius * 0.5)
        y2 = y + math.sin(angle + 2.1) * (radius * 0.5)

        pygame.draw.line(
            surface,
            color,
            (int(x1), int(y1)),
            (int(x2), int(y2)),
            1
        )

    # State label
    font = pygame.font.SysFont(
        "consolas",
        22,
        bold=True
    )

    label = str(state).upper()

    rendered = font.render(
        label,
        True,
        color
    )

    rect = rendered.get_rect(
        center=(x, y + radius + 60)
    )

    surface.blit(
        rendered,
        rect
    )

    # Core dot
    pygame.draw.circle(
        surface,
        WHITE,
        (x, y),
        4
    )