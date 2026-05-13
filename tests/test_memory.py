import sys
import os

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.memory import (
    remember_list_item,
    recall_list,
    get_all_memory,
    clear_memory
)


print("Clearing memory...")
clear_memory()

print("Adding memory...")
remember_list_item(
    "music_genres",
    "emotional pop and sad love songs"
)

remember_list_item(
    "favorite_songs",
    "hate you the least by kyle hume"
)

remember_list_item(
    "favorite_songs",
    "confess by alex white"
)

print()
print("Music genres:")
print(
    recall_list("music_genres")
)

print()
print("Favorite songs:")
print(
    recall_list("favorite_songs")
)

print()
print("All memory:")
print(
    get_all_memory()
)

print()
print("Memory test complete.")