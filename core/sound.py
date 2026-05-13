import os
import pygame


pygame.mixer.init()


def play_sound(path):
    """
    Plays a short UI sound effect.
    Safe to call even if the sound file does not exist.
    """

    try:
        if not os.path.exists(path):
            return False

        sound = pygame.mixer.Sound(path)
        sound.play()

        return True

    except Exception as e:
        print("SOUND ERROR:", e)
        return False