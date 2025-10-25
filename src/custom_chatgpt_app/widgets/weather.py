import asyncio
import json
from pathlib import Path
from typing import Any, Literal
from urllib import request
from urllib.parse import urlencode

from pydantic import BaseModel, Field

from .common import Widget

COMPONENT_NAME = "weather"
VERSION = "0.0.1"

JS = Path(f"ui/dist/{COMPONENT_NAME}.js").read_text()
CSS = Path(f"ui/dist/{COMPONENT_NAME}.css").read_text()

HTML = (
    f'<div id="{COMPONENT_NAME}-root"></div>'
    f"<style>{CSS}</style>"
    f'<script type="module">{JS}</script>'
)

SCHEMA = {
    "type": "object",
    "properties": {
        "city": {
            "type": "string",
            "description": "The city to retrieve current weather for",
        },
        "temperature_unit": {
            "type": "string",
            "enum": ["celsius", "fahrenheit"],
            "default": "celsius",
            "description": "Temperature unit to use for the weather report",
        },
    },
    "required": ["city"],
    "additionalProperties": False,
}


class Input(BaseModel):
    city: str = Field(description="The city to retrieve current weather for")
    temperature_unit: Literal["celsius", "fahrenheit"] = Field(
        default="celsius",
        description="Temperature unit to use for the weather report",
    )


class Output(BaseModel):
    city: str = Field(description="The original city provided by the user")
    resolved_name: str | None = Field(
        default=None,
        description="The resolved geographic name returned by the weather service",
    )
    latitude: float | None = Field(
        default=None, description="Latitude of the resolved location"
    )
    longitude: float | None = Field(
        default=None, description="Longitude of the resolved location"
    )
    timezone: str | None = Field(
        default=None, description="Time zone of the resolved location"
    )
    temperature: float | None = Field(
        default=None, description="Current temperature at the location"
    )
    apparent_temperature: float | None = Field(
        default=None, description="Feels-like temperature at the location"
    )
    temperature_unit: str = Field(
        description="Unit of measurement for temperature values"
    )
    humidity: int | None = Field(
        default=None, description="Current relative humidity percentage"
    )
    wind_speed: float | None = Field(
        default=None, description="Current wind speed at the location"
    )
    wind_speed_unit: str | None = Field(
        default=None, description="Unit of measurement for wind speed"
    )
    weather_code: int | None = Field(
        default=None,
        description="Weather condition code provided by the service",
    )
    weather_description: str | None = Field(
        default=None, description="Human readable description of the weather"
    )
    observation_time: str | None = Field(
        default=None,
        description="ISO timestamp of the weather observation",
    )
    error: str | None = Field(
        default=None, description="Error message if the lookup failed"
    )


WEATHER_CODE_DESCRIPTIONS: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


async def _fetch_json(url: str) -> tuple[dict[str, Any] | None, str | None]:
    """Fetch and decode JSON from the specified URL in a background thread."""

    def _load() -> dict[str, Any]:
        with request.urlopen(url, timeout=10) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            data = response.read()
        return json.loads(data.decode(charset))

    try:
        loop = asyncio.get_running_loop()
        data = await loop.run_in_executor(None, _load)
        return data, None
    except Exception as exc:  # noqa: BLE001 - surface error message to UI
        return None, str(exc)


def _build_resolved_name(location: dict[str, Any]) -> str | None:
    parts: list[str] = []
    for key in ("name", "admin1", "country"):
        value = location.get(key)
        if value and value not in parts:
            parts.append(str(value))
    return ", ".join(parts) if parts else None


def _weather_description(code: int | None) -> str | None:
    if code is None:
        return None
    return WEATHER_CODE_DESCRIPTIONS.get(code, "Unknown conditions")


async def execute(input: Input) -> Output:
    """Retrieve the current weather for the requested city using the Open-Meteo API."""

    city_query = input.city.strip()
    if not city_query:
        return Output(
            city=input.city,
            temperature_unit=input.temperature_unit,
            error="Please provide a city name to look up the weather.",
        )

    geocode_params = urlencode(
        {
            "name": city_query,
            "count": 1,
            "language": "en",
            "format": "json",
        }
    )
    geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?{geocode_params}"
    geocode_data, geocode_error = await _fetch_json(geocode_url)

    if geocode_error:
        return Output(
            city=input.city,
            temperature_unit=input.temperature_unit,
            error=f"Unable to look up city: {geocode_error}",
        )

    results = (geocode_data or {}).get("results") or []
    if not results:
        return Output(
            city=input.city,
            temperature_unit=input.temperature_unit,
            error=f"No matching locations found for '{city_query}'.",
        )

    location = results[0]
    latitude = location.get("latitude")
    longitude = location.get("longitude")
    timezone = location.get("timezone")
    resolved_name = _build_resolved_name(location)

    if latitude is None or longitude is None:
        return Output(
            city=input.city,
            temperature_unit=input.temperature_unit,
            resolved_name=resolved_name,
            timezone=timezone,
            error="Location coordinates are missing for the resolved city.",
        )

    weather_query = urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": ",".join(
                [
                    "temperature_2m",
                    "apparent_temperature",
                    "relative_humidity_2m",
                    "wind_speed_10m",
                    "weather_code",
                ]
            ),
            "temperature_unit": input.temperature_unit,
            "wind_speed_unit": "mph",
            "timezone": timezone or "auto",
        }
    )
    weather_url = f"https://api.open-meteo.com/v1/forecast?{weather_query}"
    weather_data, weather_error = await _fetch_json(weather_url)

    if weather_error:
        return Output(
            city=input.city,
            temperature_unit=input.temperature_unit,
            resolved_name=resolved_name,
            latitude=latitude,
            longitude=longitude,
            timezone=timezone,
            error=f"Unable to fetch weather data: {weather_error}",
        )

    current = (weather_data or {}).get("current") or {}
    current_units = (weather_data or {}).get("current_units") or {}

    if not current:
        return Output(
            city=input.city,
            temperature_unit=current_units.get(
                "temperature_2m", input.temperature_unit
            ),
            resolved_name=resolved_name,
            latitude=latitude,
            longitude=longitude,
            timezone=timezone,
            error="Weather data is not available for the resolved location.",
        )

    temperature_value = current.get("temperature_2m")
    apparent_temperature_value = current.get("apparent_temperature")
    humidity_value = current.get("relative_humidity_2m")
    wind_speed_value = current.get("wind_speed_10m")
    weather_code_value = current.get("weather_code")

    return Output(
        city=input.city,
        resolved_name=resolved_name,
        latitude=latitude,
        longitude=longitude,
        timezone=timezone,
        temperature=temperature_value,
        apparent_temperature=apparent_temperature_value,
        temperature_unit=current_units.get("temperature_2m", input.temperature_unit),
        humidity=humidity_value,
        wind_speed=wind_speed_value,
        wind_speed_unit=current_units.get("wind_speed_10m"),
        weather_code=weather_code_value,
        weather_description=_weather_description(weather_code_value),
        observation_time=current.get("time"),
        error=None,
    )


weather_widget = Widget[Input, Output](
    identifier=f"{COMPONENT_NAME}-{VERSION}",
    title="Check the current weather in a city",
    template_uri=f"ui://widget/{COMPONENT_NAME}.html",
    invoking="Fetching current weather...",
    invoked="Weather updated!",
    html=HTML,
    response_text="Retrieved current weather information!",
    _schema=SCHEMA,
    _input_model=Input,
    _execute=execute,
)
