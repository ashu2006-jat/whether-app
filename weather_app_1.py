"""
🌤️ Weather Dashboard — Beginner Python + Web API Project
=========================================================
Concepts covered:
  - Calling a REST API with the `requests` library
  - Parsing JSON responses
  - Functions with parameters and return values
  - Error handling with try/except
  - f-strings and formatted output
  - Command-line input with input()

API used: Open-Meteo (https://open-meteo.com/) — FREE, no API key needed!
"""

import requests


# ── 1. GEOCODING ─────────────────────────────────────────────────────────────
def get_coordinates(city_name: str) -> dict | None:
    """
    Convert a city name to latitude/longitude using the Open-Meteo geocoding API.

    Args:
        city_name: Name of the city, e.g. "London"

    Returns:
        A dict with keys: name, country, latitude, longitude
        Or None if the city wasn't found.
    """
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city_name,
        "count": 1,          # We only want the top result
        "language": "en",
        "format": "json",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()          # Raises an error for 4xx/5xx codes
        data = response.json()

        if not data.get("results"):          # City not found
            return None

        result = data["results"][0]
        return {
            "name":      result["name"],
            "country":   result.get("country", "Unknown"),
            "latitude":  result["latitude"],
            "longitude": result["longitude"],
        }

    except requests.exceptions.ConnectionError:
        print("❌ No internet connection. Please check your network.")
        return None
    except requests.exceptions.Timeout:
        print("❌ Request timed out. Try again later.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ An error occurred: {e}")
        return None


# ── 2. WEATHER FETCHING ───────────────────────────────────────────────────────
def get_weather(latitude: float, longitude: float) -> dict | None:
    """
    Fetch current weather + 3-day forecast for the given coordinates.

    Returns a dict with current conditions and a list of daily forecasts.
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude":  latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "weather_code",
            "wind_speed_10m",
        ],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "weather_code",
            "precipitation_sum",
        ],
        "forecast_days": 4,
        "timezone": "auto",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        print(f"❌ Could not fetch weather data: {e}")
        return None


# ── 3. HELPERS ────────────────────────────────────────────────────────────────
def weather_emoji(code: int) -> str:
    """
    Return an emoji based on the WMO weather interpretation code.
    Full code list: https://open-meteo.com/en/docs#weathervariables
    """
    if code == 0:
        return "☀️"
    elif code in (1, 2):
        return "🌤️"
    elif code == 3:
        return "☁️"
    elif code in (45, 48):
        return "🌫️"
    elif code in (51, 53, 55, 61, 63, 65):
        return "🌧️"
    elif code in (71, 73, 75, 77):
        return "❄️"
    elif code in (80, 81, 82):
        return "🌦️"
    elif code in (95, 96, 99):
        return "⛈️"
    else:
        return "🌡️"


def weather_description(code: int) -> str:
    """Map WMO code to a human-readable description."""
    descriptions = {
        0:  "Clear sky",
        1:  "Mainly clear",
        2:  "Partly cloudy",
        3:  "Overcast",
        45: "Fog",
        48: "Icy fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snowfall",
        73: "Moderate snowfall",
        75: "Heavy snowfall",
        77: "Snow grains",
        80: "Slight showers",
        81: "Moderate showers",
        82: "Violent showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Heavy thunderstorm with hail",
    }
    return descriptions.get(code, "Unknown")


def format_day(date_str: str) -> str:
    """Convert '2024-06-07' → 'Fri 07 Jun'."""
    from datetime import datetime
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return dt.strftime("%a %d %b")


# ── 4. DISPLAY ────────────────────────────────────────────────────────────────
def display_weather(city_info: dict, weather_data: dict) -> None:
    """Print a nicely formatted weather report to the terminal."""
    current = weather_data["current"]
    daily   = weather_data["daily"]

    temp       = current["temperature_2m"]
    feels_like = current["apparent_temperature"]
    humidity   = current["relative_humidity_2m"]
    wind       = current["wind_speed_10m"]
    code       = current["weather_code"]
    emoji      = weather_emoji(code)
    desc       = weather_description(code)

    width = 52
    line  = "─" * width

    print(f"\n{'═' * width}")
    print(f"  {emoji}  {city_info['name']}, {city_info['country']}".center(width))
    print(f"{'═' * width}")

    # Current conditions
    print(f"\n  {'CURRENT CONDITIONS':}")
    print(f"  {line}")
    print(f"  🌡️  Temperature  : {temp:>6.1f} °C  (feels like {feels_like:.1f} °C)")
    print(f"  💧  Humidity     : {humidity:>6} %")
    print(f"  💨  Wind Speed   : {wind:>6.1f} km/h")
    print(f"  🌥️  Condition    : {desc}")

    # 4-day forecast
    print(f"\n  {'4-DAY FORECAST':}")
    print(f"  {line}")
    print(f"  {'Day':<12} {'Cond':<22} {'High':>5}  {'Low':>5}  {'Rain':>6}")
    print(f"  {'-'*12} {'-'*22} {'-'*5}  {'-'*5}  {'-'*6}")

    for i in range(4):
        day   = format_day(daily["time"][i])
        high  = daily["temperature_2m_max"][i]
        low   = daily["temperature_2m_min"][i]
        rain  = daily["precipitation_sum"][i]
        d_code = daily["weather_code"][i]
        d_emoji = weather_emoji(d_code)
        d_desc  = weather_description(d_code)

        label = f"{d_emoji} {d_desc}"
        print(f"  {day:<12} {label:<22} {high:>4.1f}°  {low:>4.1f}°  {rain:>5.1f}mm")

    print(f"\n{'═' * width}\n")


# ── 5. MAIN PROGRAM ───────────────────────────────────────────────────────────
def main():
    print("\n🌤️  Welcome to the Python Weather Dashboard!")
    print("   Powered by Open-Meteo (no API key required)\n")

    while True:
        city_input = input("Enter a city name (or 'quit' to exit): ").strip()

        if city_input.lower() in ("quit", "exit", "q"):
            print("\n👋 Goodbye!\n")
            break

        if not city_input:
            print("⚠️  Please enter a city name.\n")
            continue

        print(f"\n🔍 Looking up '{city_input}'...")
        city_info = get_coordinates(city_input)

        if city_info is None:
            print(f"⚠️  City '{city_input}' not found. Try a different spelling.\n")
            continue

        print(f"📍 Found: {city_info['name']}, {city_info['country']}")
        print("⏳ Fetching weather data...")

        weather_data = get_weather(city_info["latitude"], city_info["longitude"])

        if weather_data is None:
            print("⚠️  Could not retrieve weather. Please try again.\n")
            continue

        display_weather(city_info, weather_data)

        again = input("Search another city? (y/n): ").strip().lower()
        if again != "y":
            print("\n👋 Goodbye!\n")
            break
        print()


if __name__ == "__main__":
    main()
