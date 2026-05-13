import requests


def get_weather(city):
    """
    Simple wttr.in weather.
    """

    try:
        city = city.strip()

        url = f"https://wttr.in/{city}?format=3"

        response = requests.get(
            url,
            timeout=8
        )

        text = response.text.strip()

        if not text:
            return "Weather unavailable."

        return text.replace("+", "")

    except Exception as e:
        print("WEATHER ERROR:", e)
        return "Weather unavailable."