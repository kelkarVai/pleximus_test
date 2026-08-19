"""Weather tool backed by the free Open-Meteo API (geocoding + forecast)."""

import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 10

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Heavy freezing rain",
    71: "Slight snow fall", 73: "Moderate snow fall", 75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    85: "Slight snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}


class WeatherError(Exception):
    pass


def get_weather(city: str) -> dict:
    if not city or not str(city).strip():
        raise WeatherError("City name is empty")

    try:
        geo_resp = requests.get(
            GEOCODE_URL, params={"name": city.strip(), "count": 1}, timeout=TIMEOUT_SECONDS
        )
        geo_resp.raise_for_status()
    except requests.Timeout:
        raise WeatherError("Geocoding request timed out")
    except requests.RequestException as exc:
        raise WeatherError(f"Geocoding request failed: {exc}")

    geo_data = geo_resp.json() if geo_resp.content else {}
    results = geo_data.get("results")
    if not results:
        raise WeatherError(f'Could not find a location named "{city}"')

    place = results[0]
    lat, lon = place.get("latitude"), place.get("longitude")
    resolved_name = place.get("name", city)
    country = place.get("country", "")

    try:
        forecast_resp = requests.get(
            FORECAST_URL,
            params={"latitude": lat, "longitude": lon, "current_weather": "true"},
            timeout=TIMEOUT_SECONDS,
        )
        forecast_resp.raise_for_status()
    except requests.Timeout:
        raise WeatherError("Weather request timed out")
    except requests.RequestException as exc:
        raise WeatherError(f"Weather request failed: {exc}")

    forecast_data = forecast_resp.json() if forecast_resp.content else {}
    current = forecast_data.get("current_weather")
    if not current:
        raise WeatherError("Weather service returned an empty response")

    code = current.get("weathercode")
    return {
        "city": resolved_name,
        "country": country,
        "latitude": lat,
        "longitude": lon,
        "temperature_c": current.get("temperature"),
        "windspeed_kmh": current.get("windspeed"),
        "condition": WEATHER_CODES.get(code, "Unknown"),
        "source": "Open-Meteo",
    }
