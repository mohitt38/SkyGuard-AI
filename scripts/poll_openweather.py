"""Fetch current city weather from OpenWeatherMap and POST it into SkyGuard.

Software-only live feed. No hardware. Reads OPENWEATHER_API_KEY from the
environment or the repo-root .env file. Never prints the key.

Usage (venv active, backend already running):

    python scripts/poll_openweather.py --once
    python scripts/poll_openweather.py
    python scripts/poll_openweather.py --city Mumbai --interval 300
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


def load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key and key not in os.environ:
            os.environ[key] = value


def station_id_for(city: str, override: str | None) -> str:
    if override:
        return override[:64]
    slug = re.sub(r"[^A-Za-z0-9]+", "_", city.strip()).strip("_").upper() or "CITY"
    return f"LIVE_{slug}"[:64]


def fetch_weather(api_key: str, city: str) -> dict:
    query = urllib.parse.urlencode({"q": city, "appid": api_key, "units": "metric"})
    request = urllib.request.Request(f"{OPENWEATHER_URL}?{query}", method="GET")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        if exc.code == 401:
            raise SystemExit(
                "OpenWeather rejected the key (401). Wait up to 2 hours after creating "
                "a new key, then check OPENWEATHER_API_KEY in .env."
            ) from exc
        if exc.code == 404:
            raise SystemExit(f"City not found: {city}. Try Delhi or Mumbai.") from exc
        if exc.code == 429:
            raise SystemExit("OpenWeather rate limit hit. Wait a few minutes and retry.") from exc
        raise SystemExit(f"OpenWeather HTTP {exc.code}: {body[:300]}") from exc


def to_observation(payload: dict, station_id: str) -> dict:
    main = payload.get("main") or {}
    if "temp" not in main:
        raise SystemExit(f"OpenWeather response missing temperature: {payload}")
    observed_at = datetime.fromtimestamp(int(payload.get("dt", time.time())), tz=timezone.utc)
    return {
        "station_id": station_id,
        "timestamp": observed_at.isoformat().replace("+00:00", "Z"),
        "temperature_c": float(main["temp"]),
        "pressure_hpa": float(main["pressure"]) if main.get("pressure") is not None else None,
        "humidity_pct": float(main["humidity"]) if main.get("humidity") is not None else None,
    }


def post_observation(api_base: str, observation: dict) -> tuple[int, dict]:
    body = json.dumps(observation).encode("utf-8")
    request = urllib.request.Request(
        f"{api_base.rstrip('/')}/api/v1/observations",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(raw)
        except json.JSONDecodeError:
            detail = {"detail": raw}
        return exc.code, detail


def ingest_once(api_key: str, city: str, station_id: str, api_base: str) -> int:
    weather = fetch_weather(api_key, city)
    observation = to_observation(weather, station_id)
    place = weather.get("name") or city
    status, result = post_observation(api_base, observation)
    if status in {200, 201}:
        obs = result.get("observation", {})
        print(
            f"OK {place} -> {obs.get('station_id')} "
            f"{observation['temperature_c']:.1f}°C "
            f"{observation['pressure_hpa']} hPa "
            f"{observation['humidity_pct']}% "
            f"@ {observation['timestamp']}"
        )
        return 0
    if status == 409:
        print(f"Skip duplicate {station_id} @ {observation['timestamp']} (OpenWeather has not refreshed yet)")
        return 0
    if status == 0 or "refused" in str(result).lower():
        raise SystemExit("SkyGuard backend is not reachable. Start it on http://127.0.0.1:8000 first.")
    raise SystemExit(f"SkyGuard ingest failed ({status}): {result}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Post OpenWeather city weather into SkyGuard.")
    parser.add_argument("--city", default=os.environ.get("OPENWEATHER_CITY", "Delhi"))
    parser.add_argument("--station-id", default=os.environ.get("OPENWEATHER_STATION_ID") or None)
    parser.add_argument("--interval", type=int, default=int(os.environ.get("OPENWEATHER_INTERVAL_SEC", "600")))
    parser.add_argument("--once", action="store_true", help="Fetch and post one reading, then exit")
    parser.add_argument("--api-base", default=os.environ.get("SKYGUARD_API_BASE", "http://127.0.0.1:8000"))
    return parser.parse_args()


def main() -> int:
    load_dotenv(ROOT / ".env")
    args = parse_args()
    api_key = (os.environ.get("OPENWEATHER_API_KEY") or "").strip()
    if not api_key:
        print("Put your OpenWeather key in the repo-root .env file as OPENWEATHER_API_KEY=...", file=sys.stderr)
        return 2
    station_id = station_id_for(args.city, args.station_id)
    print(f"City={args.city} station={station_id} api={args.api_base} interval={args.interval}s")
    if args.once:
        return ingest_once(api_key, args.city, station_id, args.api_base)
    while True:
        ingest_once(api_key, args.city, station_id, args.api_base)
        time.sleep(max(60, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
