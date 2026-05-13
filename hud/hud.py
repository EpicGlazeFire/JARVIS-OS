import pygame

from core.state import STATE
from core.config import load_config

from hud.orb import draw_orb
from hud.radar import draw_radar
from hud.effects import (
    draw_grid,
    draw_scanlines,
    draw_particles,
    draw_corner_lines
)
from hud.widgets import (
    draw_status_panel,
    draw_ai_stream,
    draw_controls,
    draw_footer,
    draw_clock
)


CONFIG = load_config()

WIDTH = CONFIG.get(
    "hud_width",
    1280
)

HEIGHT = CONFIG.get(
    "hud_height",
    720
)


def start_hud():
    pygame.init()

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption(
        "JARVIS V3 HUD"
    )

    clock = pygame.time.Clock()

    tick = 0

    while STATE.running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                STATE.running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    STATE.running = False

        screen.fill(
            (0, 0, 0)
        )

        # background effects
        draw_grid(
            screen,
            WIDTH,
            HEIGHT,
            tick
        )

        draw_particles(
            screen,
            WIDTH,
            HEIGHT,
            tick
        )

        draw_scanlines(
            screen,
            WIDTH,
            HEIGHT,
            tick
        )

        draw_corner_lines(
            screen,
            WIDTH,
            HEIGHT
        )

        # center orb
        draw_orb(
            screen,
            WIDTH // 2,
            HEIGHT // 2 - 35,
            STATE.get_mode(),
            tick
        )

        # radar
        draw_radar(
            screen,
            180,
            HEIGHT - 170,
            95,
            tick
        )

        # panels
        draw_status_panel(
            screen,
            30,
            30
        )

        draw_controls(
            screen,
            30,
            210
        )

        draw_clock(
            screen,
            WIDTH - 300,
            HEIGHT - 135
        )

        draw_ai_stream(
            screen,
            WIDTH - 450,
            30,
            410,
            300
        )

        draw_footer(
            screen,
            WIDTH,
            HEIGHT
        )

        pygame.display.flip()

        tick += 1

        clock.tick(60)

    pygame.quit()