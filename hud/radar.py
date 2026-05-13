import pygame
import math


CYAN = (0, 255, 255)
DIM = (0, 80, 90)
GREEN = (0, 255, 120)


def draw_radar(surface, x, y, radius, tick):
    """
    Draws radar sweep animation.
    """

    pygame.draw.circle(
        surface,
        DIM,
        (x, y),
        radius,
        1
    )

    pygame.draw.circle(
        surface,
        DIM,
        (x, y),
        int(radius * 0.66),
        1
    )

    pygame.draw.circle(
        surface,
        DIM,
        (x, y),
        int(radius * 0.33),
        1
    )

    pygame.draw.line(
        surface,
        DIM,
        (x - radius, y),
        (x + radius, y),
        1
    )

    pygame.draw.line(
        surface,
        DIM,
        (x, y - radius),
        (x, y + radius),
        1
    )

    angle = tick * 0.045

    end_x = x + math.cos(angle) * radius
    end_y = y + math.sin(angle) * radius

    pygame.draw.line(
        surface,
        CYAN,
        (x, y),
        (end_x, end_y),
        2
    )

    # moving fake contacts
    for i in range(4):
        dot_angle = angle + i * 1.45

        dot_r = radius * (0.25 + i * 0.16)

        dx = math.cos(dot_angle) * dot_r
        dy = math.sin(dot_angle) * dot_r

        pygame.draw.circle(
            surface,
            GREEN,
            (int(x + dx), int(y + dy)),
            3
        )