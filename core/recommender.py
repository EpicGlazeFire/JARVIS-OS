import requests
import re

from core.config import load_config
from core.speech_queue import SPEECH_QUEUE
from core.priorities import NORMAL
from core.memory import (
    remember_list_item,
    recall_list,
    get_all_memory,
    clear_memory
)


OLLAMA_URL = "http://localhost:11434/api/generate"


# =========================
# SPEECH HELPER
# =========================

def speak_recommendation(text):
    SPEECH_QUEUE.add(
        text,
        NORMAL
    )

    return True


# =========================
# CLEAN HELPERS
# =========================

def clean_text(text):
    text = str(text).strip()

    text = text.replace("\n", " ")

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def remove_phrases(text, phrases):
    cleaned = text.lower().strip()

    for phrase in phrases:
        cleaned = cleaned.replace(
            phrase,
            ""
        )

    cleaned = cleaned.strip(" .,!?")

    cleaned = re.sub(
        r"\s+",
        " ",
        cleaned
    )

    return cleaned.strip()


# =========================
# MEMORY SAVE HELPERS
# =========================

def save_music_preference(cmd):
    """
    Saves genres / artists / songs from commands like:

    jarvis remember i like emotional pop
    jarvis remember i like hate you the least by kyle hume
    jarvis my favorite song is confess by alex white
    """

    remove = [
        "jarvis",
        "remember that",
        "remember",
        "i really like",
        "i like",
        "my favorite song is",
        "my favorite songs are",
        "favorite song is",
        "favorite songs are",
        "my favorite genre is",
        "my favorite genres are",
        "favorite genre is",
        "favorite genres are",
        "music i like is",
        "songs i like are",
        "genres i like are",
        "song i like is",
        "genre i like is"
    ]

    cleaned = remove_phrases(
        cmd,
        remove
    )

    if not cleaned:
        speak_recommendation(
            "I did not catch what music preference you wanted me to remember."
        )
        return True

    genre_words = [
        "pop",
        "rock",
        "rap",
        "country",
        "indie",
        "emo",
        "metal",
        "phonk",
        "lofi",
        "love songs",
        "sad songs",
        "breakup songs",
        "emotional",
        "acoustic",
        "hyperpop",
        "alternative",
        "rnb",
        "r&b",
        "trap",
        "punk"
    ]

    # If it has "by", treat as song/artist.
    if " by " in cleaned:
        remember_list_item(
            "favorite_songs",
            cleaned
        )

        speak_recommendation(
            f"I will remember you like {cleaned}."
        )

        return True

    # Genre/vibe memory.
    if any(word in cleaned for word in genre_words):
        remember_list_item(
            "music_genres",
            cleaned
        )

        speak_recommendation(
            f"I will remember you like {cleaned}."
        )

        return True

    # General music preference fallback.
    remember_list_item(
        "music_preferences",
        cleaned
    )

    speak_recommendation(
        f"I will remember that music preference: {cleaned}."
    )

    return True


def save_food_preference(cmd):
    """
    Saves food preference.
    """

    remove = [
        "jarvis",
        "remember that",
        "remember",
        "i really like",
        "i like",
        "my favorite food is",
        "favorite food is",
        "foods i like are",
        "food i like is",
        "meals i like are",
        "meal i like is"
    ]

    cleaned = remove_phrases(
        cmd,
        remove
    )

    if not cleaned:
        speak_recommendation(
            "I did not catch what food preference you wanted me to remember."
        )
        return True

    remember_list_item(
        "food_preferences",
        cleaned
    )

    speak_recommendation(
        f"I will remember you like {cleaned}."
    )

    return True


def save_general_preference(cmd):
    """
    Saves general preference if no category is detected.
    """

    remove = [
        "jarvis",
        "remember that",
        "remember",
        "i really like",
        "i like"
    ]

    cleaned = remove_phrases(
        cmd,
        remove
    )

    if not cleaned:
        speak_recommendation(
            "I did not catch what you wanted me to remember."
        )
        return True

    remember_list_item(
        "general_preferences",
        cleaned
    )

    speak_recommendation(
        f"I will remember that preference: {cleaned}."
    )

    return True


# =========================
# AI RECOMMENDATION ENGINE
# =========================

def ask_recommender(prompt, max_tokens=120):
    """
    Uses local Ollama to generate a memory-based recommendation.
    """

    try:
        config = load_config()

        model = config.get(
            "ai_model",
            "phi3"
        )

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.55,
                    "top_p": 0.85,
                    "num_predict": max_tokens,
                    "stop": [
                        "User:",
                        "Assistant:",
                        "Jarvis:",
                        "JARVIS:",
                        "---"
                    ]
                }
            },
            timeout=70
        )

        data = response.json()

        answer = data.get(
            "response",
            ""
        )

        return clean_text(answer)

    except Exception as e:
        print("RECOMMENDER ERROR:", e)
        return ""


# =========================
# RECOMMENDATION TYPES
# =========================

def recommend_song(cmd):
    genres = recall_list("music_genres")
    songs = recall_list("favorite_songs")
    preferences = recall_list("music_preferences")

    if not genres and not songs and not preferences:
        speak_recommendation(
            "I do not know your music taste yet. Tell me a few genres or songs you like first."
        )
        return True

    prompt = f"""
You are Jarvis, a music recommendation assistant.

The user wants a song recommendation.

Known music taste:
Genres or vibes: {genres}
Favorite songs: {songs}
Other music preferences: {preferences}

Rules:
- Recommend exactly one real song.
- Do not recommend a song already listed as a favorite.
- Match the user's taste.
- Keep it short.
- Include song title and artist.
- Give one short reason.
- Do not make up fake songs.
- Do not list multiple songs.

User request:
{cmd}

Answer format:
I recommend: <song> by <artist>.
Reason: <short reason>.
"""

    answer = ask_recommender(
        prompt,
        max_tokens=110
    )

    if not answer:
        answer = (
            "I could not generate a song recommendation right now. "
            "Try adding a few more songs or genres to memory."
        )

    speak_recommendation(answer)

    return True


def recommend_meal(cmd):
    foods = recall_list("food_preferences")

    prompt = f"""
You are Jarvis, a meal recommendation assistant.

Known food preferences:
{foods}

User request:
{cmd}

Rules:
- Recommend exactly one meal.
- If preferences are empty, give a simple normal meal.
- Keep it short.
- Do not be fancy unless asked.
- Do not list multiple meals.

Answer format:
I recommend: <meal>.
Reason: <short reason>.
"""

    answer = ask_recommender(
        prompt,
        max_tokens=90
    )

    if not answer:
        answer = (
            "I recommend grilled chicken, rice, and vegetables. "
            "Simple, filling, and balanced."
        )

    speak_recommendation(answer)

    return True


def recommend_movie(cmd):
    memory = get_all_memory()

    prompt = f"""
You are Jarvis, a movie recommendation assistant.

User memory:
{memory}

User request:
{cmd}

Rules:
- Recommend exactly one real movie.
- Keep it short.
- Give one short reason.
- Do not list multiple movies.

Answer format:
I recommend: <movie>.
Reason: <short reason>.
"""

    answer = ask_recommender(
        prompt,
        max_tokens=90
    )

    if not answer:
        answer = (
            "I recommend Iron Man. "
            "It fits the Jarvis energy."
        )

    speak_recommendation(answer)

    return True


def recommend_activity(cmd):
    memory = get_all_memory()

    prompt = f"""
You are Jarvis, a practical personal assistant.

User memory:
{memory}

User request:
{cmd}

Rules:
- Recommend exactly one thing to do.
- Make it practical and realistic.
- Keep it short.
- Do not list multiple options.

Answer format:
I recommend: <activity>.
Reason: <short reason>.
"""

    answer = ask_recommender(
        prompt,
        max_tokens=90
    )

    if not answer:
        answer = (
            "I recommend working on Jarvis for 30 minutes, "
            "then taking a short break."
        )

    speak_recommendation(answer)

    return True


# =========================
# MAIN HANDLERS
# =========================

def handle_recommendation(cmd):
    """
    Handles recommendation requests.

    Examples:
    - recommend me a song
    - recommend me a meal
    - what should I eat
    - recommend a movie
    - what should I do
    """

    cmd = cmd.lower().strip()

    if (
        "song" in cmd
        or "music" in cmd
        or "listen to" in cmd
        or "track" in cmd
    ):
        return recommend_song(cmd)

    if (
        "meal" in cmd
        or "food" in cmd
        or "eat" in cmd
        or "dinner" in cmd
        or "lunch" in cmd
        or "breakfast" in cmd
    ):
        return recommend_meal(cmd)

    if (
        "movie" in cmd
        or "film" in cmd
        or "watch" in cmd
    ):
        return recommend_movie(cmd)

    if (
        "do" in cmd
        or "activity" in cmd
        or "bored" in cmd
    ):
        return recommend_activity(cmd)

    return recommend_activity(cmd)


def handle_preference_memory(cmd):
    """
    Saves user preference memories.
    """

    lower = cmd.lower()

    music_words = [
        "song",
        "songs",
        "music",
        "genre",
        "genres",
        "artist",
        "artists",
        "album",
        "albums",
        "pop",
        "rock",
        "rap",
        "country",
        "indie",
        "emo",
        "lofi",
        "sad",
        "breakup",
        "emotional",
        "acoustic",
        "metal",
        "phonk"
    ]

    food_words = [
        "food",
        "meal",
        "eat",
        "burger",
        "chicken",
        "pizza",
        "tacos",
        "pasta",
        "rice",
        "salad",
        "sandwich",
        "steak",
        "breakfast",
        "lunch",
        "dinner"
    ]

    if any(word in lower for word in music_words):
        return save_music_preference(cmd)

    if any(word in lower for word in food_words):
        return save_food_preference(cmd)

    return save_general_preference(cmd)


def handle_memory_query(cmd):
    """
    Reads memory back to the user.
    """

    memory = get_all_memory()

    if not memory:
        speak_recommendation(
            "I do not have any saved preferences yet."
        )
        return True

    if "music" in cmd or "song" in cmd:
        genres = recall_list("music_genres")
        songs = recall_list("favorite_songs")
        preferences = recall_list("music_preferences")

        speak_recommendation(
            f"Your music memory includes genres {genres}, favorite songs {songs}, and preferences {preferences}."
        )
        return True

    if "food" in cmd or "meal" in cmd or "eat" in cmd:
        foods = recall_list("food_preferences")

        speak_recommendation(
            f"Your food preferences are {foods}."
        )
        return True

    speak_recommendation(
        f"Here is what I remember: {memory}"
    )

    return True


def handle_clear_memory(cmd):
    """
    Clears all memory.
    """

    clear_memory()

    speak_recommendation(
        "All memory cleared."
    )

    return True