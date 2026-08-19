import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

def get_weather(city: str, timeout: int = 15):
    if not city or not city.strip():
        return {"error": "City name is empty"}

    try:
        geo = requests.get(GEOCODE_URL, params={"name": city, "count": 1, "language": "en", "format": "json"}, timeout=timeout)
        geo.raise_for_status()
        geo_data = geo.json()

        if "results" not in geo_data or not geo_data["results"]:
            return {"error": f"Could not find location '{city}'"}

        loc = geo_data["results"][0]
        lat, lon = loc["latitude"], loc["longitude"]
        resolved_name = f"{loc.get('name', city)}, {loc.get('country', '')}".strip(", ")

        weather = requests.get(
            WEATHER_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,wind_speed_10m,weather_code",
                "timezone": "auto",
            },
            timeout=timeout
        )
        weather.raise_for_status()
        w_data = weather.json()
        current = w_data.get("current")

        if not current:
            return {"error": "Empty weather response"}

        return {
            "city": resolved_name,
            "source": "Open-Meteo",
            "temperature_c": current.get("temperature_2m"),
            "feels_like_c": current.get("apparent_temperature"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "weather_code": current.get("weather_code"),
            "latitude": lat,
            "longitude": lon,
        }

    except requests.Timeout:
        return {"error": "Weather API timeout"}
    except requests.RequestException:
        return {"error": "Weather API failure"}
    except Exception:
        return {"error": "Unexpected weather tool error"}