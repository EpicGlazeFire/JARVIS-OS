import sys
import os
import time

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from systems.system_controls import volume_up, volume_down, mute
from systems.live_data import get_weather


print("Testing weather...")
print(get_weather("Muskogee, Oklahoma"))

time.sleep(1)

print("Testing volume up...")
volume_up()

time.sleep(1)

print("Testing volume down...")
volume_down()

time.sleep(1)

print("Testing mute...")
mute()

print("System tests complete.")