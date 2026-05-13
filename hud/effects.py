import pygame
import random


CYAN_DARK = (0, 60, 70)
CYAN = (0, 255, 255)
BLUE_DARK = (0, 30, 45)


def draw_grid(surface, width, height, tick):
    """
    Moving background grid.
    """

    spacing = 40

    offset = tick % spacing

    for x in range(-spacing, width + spacing, spacing):
        pygame.draw.line(
            surface,
            CYAN_DARK,
            (x + offset, 0),
            (x + offset, height),
            1
        )

    for y in range(-spacing, height + spacing, spacing):
        pygame.draw.line(
            surface,
            CYAN_DARK,
            (0, y + offset),
            (width, y + offset),
            1
        )


def draw_scanlines(surface, width, height, tick):
    """
    Light hologram scanlines.
    """

    for y in range(0, height, 7):
        line = pygame.Surface(
            (width, 1),
            pygame.SRCALPHA
        )

        line.fill(
            (0, 255, 255, 20)
        )

        surface.blit(
            line,
            (0, y)
        )

    scan_y = tick % height

    scan = pygame.Surface(
        (width, 3),
        pygame.SRCALPHA
    )

    scan.fill(
        (0, 255, 255, 75)
    )

    surface.blit(
        scan,
        (0, scan_y)
    )


def draw_particles(surface, width, height, tick):
    """
    Random small hologram particles.
    """

    random.seed(tick // 3)

    for _ in range(30):
        x = random.randint(0, width)
        y = random.randint(0, height)

        pygame.draw.circle(
            surface,
            CYAN_DARK,
            (x, y),
            1
        )


def draw_corner_lines(surface, width, height):
    """
    Cinematic HUD corner brackets.
    """

    color = CYAN

    length = 70
    margin = 24

    # top-left
    pygame.draw.line(
        surface,
        color,
        (margin, margin),
        (margin + length, margin),
        2
    )
    pygame.draw.line(
        surface,
        color,
        (margin, margin),
        (margin, margin + length),
        2
    )

    # top-right
    pygame.draw.line(
        surface,
        color,
        (width - margin, margin),
        (width - margin - length, margin),
        2
    )
    pygame.draw.line(
        surface,
        color,
        (width - margin, margin),
        (width - margin, margin + length),
        2
    )

    # bottom-left
    pygame.draw.line(
        surface,
        color,
        (margin, height - margin),
        (margin + length, height - margin),
        2
    )
    pygame.draw.line(
        surface,
        color,
        (margin, height - margin),
        (margin, height - margin - length),
        2
    )

    # bottom-right
    pygame.draw.line(
        surface,
        color,
        (width - margin, height - margin),
        (width - margin - length, height - margin),
        2
    )
    pygame.draw.line(
        surface,
        color,
        (width - margin, height - margin),
        (width - margin, height - margin - length),
        2
    )