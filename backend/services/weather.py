"""
Weather service — fetches current conditions from OpenWeatherMap.
Docs: https://openweathermap.org/current
"""
import httpx
from schemas import WeatherData
from config import get_settings

_BASE = "https://api.openweathermap.org/data/2.5/weather"


async def fetch_weather(city: str | None = None) -> WeatherData:
    settings = get_settings()
    params = {
        "appid": settings.openweather_api_key,
        "units": settings.weather_units,
    }
    if city:
        params["q"] = city
    else:
        params["lat"] = settings.default_latitude
        params["lon"] = settings.default_longitude

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(_BASE, params=params)
        resp.raise_for_status()
        data = resp.json()

    return WeatherData(
        city=data["name"],
        temperature=round(data["main"]["temp"], 1),
        feels_like=round(data["main"]["feels_like"], 1),
        description=data["weather"][0]["description"].capitalize(),
        humidity=data["main"]["humidity"],
        wind_speed=data["wind"]["speed"],
        icon=data["weather"][0]["icon"],
    )
