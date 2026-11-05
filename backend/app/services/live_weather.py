"""Pull current weather for a map location into ingest."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateObservationError, SkyguardError
from app.core.paths import project_root
from app.schemas.observation import IngestResponse, LiveWeatherRequest, ObservationCreate
from app.services.ingest import ingest_observation

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def _load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key and not (os.environ.get(key) or "").strip():
            os.environ[key] = value


def _load_env_files() -> None:
    root = project_root()
    for path in (root / ".env", root / "backend" / ".env", Path.cwd() / ".env"):
        _load_dotenv(path)


def _station_id(place: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", place.strip()).strip("_").upper() or "LOCAL"
    return f"LIVE_{slug}"[:64]


def _http_json(url: str) -> dict:
    request = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SkyguardError(f"Weather HTTP {exc.code}: {body[:180]}", status_code=502) from exc
    except urllib.error.URLError as exc:
        raise SkyguardError(f"Could not reach weather service: {exc.reason}", status_code=502) from exc


def _openweather_key() -> str:
    _load_env_files()
    api_key = (os.environ.get("OPENWEATHER_API_KEY") or "").strip()
    if not api_key:
        raise SkyguardError(
            "OPENWEATHER_API_KEY is missing. Put it in the repo-root .env file.",
            status_code=400,
        )
    return api_key


def _fetch_openweather(api_key: str, query: dict[str, str]) -> dict:
    params = {"appid": api_key, "units": "metric", **query}
    url = f"{OPENWEATHER_URL}?{urllib.parse.urlencode(params)}"
    try:
        return _http_json(url)
    except SkyguardError as exc:
        message = str(exc.message)
        if "401" in message:
            raise SkyguardError(
                "OpenWeather rejected the key. Wait if the key is new, then check OPENWEATHER_API_KEY.",
                status_code=401,
            ) from exc
        if "404" in message:
            raise SkyguardError("No weather found for that location.", status_code=404) from exc
        if "429" in message:
            raise SkyguardError("OpenWeather rate limit. Try again in a few minutes.", status_code=429) from exc
        raise


def _current_from_openweather(payload: dict, station_id: str) -> ObservationCreate:
    main = payload.get("main") or {}
    if "temp" not in main:
        raise SkyguardError("OpenWeather response missing temperature", status_code=502)
    return ObservationCreate(
        station_id=station_id,
        timestamp=datetime.now(timezone.utc),
        temperature_c=float(main["temp"]),
        pressure_hpa=float(main["pressure"]) if main.get("pressure") is not None else None,
        humidity_pct=float(main["humidity"]) if main.get("humidity") is not None else None,
    )


def _hourly_payload(lat: float, lon: float, past_days: int) -> dict:
    query = urllib.parse.urlencode(
        {
            "latitude": f"{lat:.4f}",
            "longitude": f"{lon:.4f}",
            "hourly": "temperature_2m,relative_humidity_2m,pressure_msl",
            "past_days": past_days,
            "forecast_days": 1,
            "timezone": "UTC",
        }
    )
    return _http_json(f"{OPEN_METEO_URL}?{query}")


def _rows_from_hourly(payload: dict, station_id: str, *, limit: int | None = 24) -> list[ObservationCreate]:
    hourly = payload.get("hourly") or {}
    times = hourly.get("time") or []
    temps = hourly.get("temperature_2m") or []
    hums = hourly.get("relative_humidity_2m") or []
    press = hourly.get("pressure_msl") or hourly.get("surface_pressure") or []
    now = datetime.now(timezone.utc)
    rows: list[ObservationCreate] = []
    for index, stamp in enumerate(times):
        parsed = datetime.fromisoformat(str(stamp)).replace(tzinfo=timezone.utc)
        if parsed >= now:
            continue
        temp = temps[index] if index < len(temps) else None
        if temp is None:
            continue
        rows.append(
            ObservationCreate(
                station_id=station_id,
                timestamp=parsed,
                temperature_c=float(temp),
                pressure_hpa=float(press[index]) if index < len(press) and press[index] is not None else None,
                humidity_pct=float(hums[index]) if index < len(hums) and hums[index] is not None else None,
            )
        )
    return rows[-limit:] if limit else rows


def _hour_medians(payload: dict, hour_utc: int) -> dict:
    from statistics import median

    hourly = payload.get("hourly") or {}
    times = hourly.get("time") or []
    temps = hourly.get("temperature_2m") or []
    now = datetime.now(timezone.utc)
    values = []
    for index, stamp in enumerate(times):
        parsed = datetime.fromisoformat(str(stamp)).replace(tzinfo=timezone.utc)
        if parsed >= now or parsed.hour != hour_utc:
            continue
        if index < len(temps) and temps[index] is not None:
            values.append(float(temps[index]))
    if not values:
        return {}
    return {"temperature_c": median(values), "n": len(values)}


def _neighbours(lat: float, lon: float) -> list[dict]:
    points = [
        ("N", lat + 0.35, lon),
        ("S", lat - 0.35, lon),
        ("E", lat, lon + 0.35),
        ("W", lat, lon - 0.35),
    ]
    rows: list[dict] = []
    for label, nlat, nlon in points:
        query = urllib.parse.urlencode(
            {
                "latitude": f"{nlat:.4f}",
                "longitude": f"{nlon:.4f}",
                "current": "temperature_2m,relative_humidity_2m,pressure_msl",
            }
        )
        try:
            payload = _http_json(f"{OPEN_METEO_URL}?{query}")
        except SkyguardError:
            continue
        current = payload.get("current") or {}
        if current.get("temperature_2m") is None:
            continue
        rows.append(
            {
                "label": label,
                "temperature_c": float(current["temperature_2m"]),
                "pressure_hpa": float(current["pressure_msl"]) if current.get("pressure_msl") is not None else None,
                "humidity_pct": float(current["relative_humidity_2m"])
                if current.get("relative_humidity_2m") is not None
                else None,
            }
        )
    return rows


def _context_for(lat: float, lon: float, hourly: dict) -> dict:
    hour = datetime.now(timezone.utc).hour
    return {
        "neighbours": _neighbours(lat, lon),
        "hour_medians": _hour_medians(hourly, hour),
    }


def _seed_history(db: Session, rows: list[ObservationCreate]) -> None:
    for row in rows:
        try:
            ingest_observation(db, row)
        except DuplicateObservationError:
            continue


def pull_live_weather(db: Session, request: LiveWeatherRequest | None = None) -> IngestResponse:
    api_key = _openweather_key()
    req = request or LiveWeatherRequest()
    if req.latitude is not None and req.longitude is not None:
        payload = _fetch_openweather(
            api_key, {"lat": f"{req.latitude:.4f}", "lon": f"{req.longitude:.4f}"}
        )
        place = str(payload.get("name") or "Local")
        station_id = _station_id(place)
        hourly = _hourly_payload(req.latitude, req.longitude, past_days=14)
        _seed_history(db, _rows_from_hourly(hourly, station_id, limit=24))
        return ingest_observation(
            db,
            _current_from_openweather(payload, station_id),
            context=_context_for(req.latitude, req.longitude, hourly),
        )

    city = (req.city or os.environ.get("OPENWEATHER_CITY") or "Udaipur").strip()
    if not city:
        raise SkyguardError("Allow location access, or send a city name.", status_code=400)
    payload = _fetch_openweather(api_key, {"q": city})
    place = str(payload.get("name") or city)
    station_id = _station_id(place)
    coords = payload.get("coord") or {}
    context = None
    if coords.get("lat") is not None and coords.get("lon") is not None:
        lat, lon = float(coords["lat"]), float(coords["lon"])
        hourly = _hourly_payload(lat, lon, past_days=14)
        _seed_history(db, _rows_from_hourly(hourly, station_id, limit=24))
        context = _context_for(lat, lon, hourly)
    return ingest_observation(db, _current_from_openweather(payload, station_id), context=context)


def demonstrate_fault(db: Session) -> IngestResponse:
    """Inject one obvious sample fault after a short normal window (presentation demo)."""
    now = datetime.now(timezone.utc)
    station_id = "DEMO_FAULT"
    for step in range(8):
        try:
            ingest_observation(
                db,
                ObservationCreate(
                    station_id=station_id,
                    timestamp=now - timedelta(minutes=10 * (8 - step)),
                    temperature_c=31.2 + 0.05 * step,
                    pressure_hpa=1009.0,
                    humidity_pct=55.0,
                ),
            )
        except DuplicateObservationError:
            continue
    typical = {
        "neighbours": [
            {"label": "N", "temperature_c": 31.1, "pressure_hpa": 1009.0, "humidity_pct": 55.0},
            {"label": "S", "temperature_c": 31.4, "pressure_hpa": 1008.6, "humidity_pct": 56.0},
            {"label": "E", "temperature_c": 30.9, "pressure_hpa": 1009.2, "humidity_pct": 54.0},
            {"label": "W", "temperature_c": 31.3, "pressure_hpa": 1008.8, "humidity_pct": 55.0},
        ],
        "hour_medians": {"temperature_c": 31.2, "n": 14},
    }
    return ingest_observation(
        db,
        ObservationCreate(
            station_id=station_id,
            timestamp=now,
            temperature_c=55.4,
            pressure_hpa=978.0,
            humidity_pct=97.0,
        ),
        context=typical,
    )
