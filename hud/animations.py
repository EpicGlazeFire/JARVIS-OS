import math


def smooth_pulse(tick, speed=0.05, amount=1.0):
    """
    Smooth sine wave pulse.
    """

    return math.sin(tick * speed) * amount


def fade_value(tick, speed=0.05, minimum=50, maximum=255):
    """
    Returns a smooth fading alpha/intensity value.
    """

    wave = (math.sin(tick * speed) + 1) / 2

    return int(minimum + wave * (maximum - minimum))


def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))