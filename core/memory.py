import json
import os


MEMORY_FILE = "data/memory.json"


def ensure_memory_file():
    """
    Makes sure data/memory.json exists.
    """

    if not os.path.exists("data"):
        os.makedirs("data")

    if not os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "w") as f:
            json.dump({}, f, indent=4)


def load_memory():
    """
    Loads all persistent memory.
    """

    ensure_memory_file()

    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)

    except Exception:
        return {}


def save_memory(memory):
    """
    Saves all persistent memory.
    """

    ensure_memory_file()

    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)


def remember(key, value):
    """
    Saves a single memory value.
    """

    memory = load_memory()

    memory[key] = value

    save_memory(memory)


def recall(key, default=None):
    """
    Recalls a single memory value.
    """

    memory = load_memory()

    return memory.get(key, default)


def remember_list_item(key, value):
    """
    Adds an item to a memory list.

    Example:
    remember_list_item("favorite_songs", "hate you the least by kyle hume")
    """

    memory = load_memory()

    if key not in memory:
        memory[key] = []

    if not isinstance(memory[key], list):
        memory[key] = []

    value = str(value).strip()

    if value and value not in memory[key]:
        memory[key].append(value)

    save_memory(memory)


def recall_list(key):
    """
    Recalls a list from memory.
    """

    memory = load_memory()

    value = memory.get(key, [])

    if isinstance(value, list):
        return value

    return []


def forget_key(key):
    """
    Deletes a memory key.
    """

    memory = load_memory()

    if key in memory:
        del memory[key]

    save_memory(memory)


def clear_memory():
    """
    Wipes all memory.
    """

    save_memory({})


def get_all_memory():
    """
    Returns all memory.
    """

    return load_memory()