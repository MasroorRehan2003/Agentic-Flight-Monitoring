"""
Minimal OpenSky starter code.
- No API key needed (anonymous access).
- Fetches live flights inside a simple lat/lon bounding box.
- Handles basic errors and rate limits.
"""

import requests
from datetime import datetime

# 1) Choose a simple bounding box (you can change these)
#   Example: around Türkiye region (rough, not exact).
MIN_LAT = 35.0
MAX_LAT = 45.0
MIN_LON = 25.0
MAX_LON = 45.0


def fetch_flights(min_lat, max_lat, min_lon, max_lon):
    """
    Call OpenSky anonymous API with a bounding box and return list of flights.

    Returns:
        list[dict]: each dict has keys like icao24, callsign, lat, lon, altitude, etc.
    """
    url = "https://opensky-network.org/api/states/all"
    params = {
        "lamin": min_lat,
        "lamax": max_lat,
        "lomin": min_lon,
        "lomax": max_lon,
    }

    try:
        resp = requests.get(url, params=params, timeout=10)
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Network error while calling OpenSky: {e}")
        return []

    # Handle common errors
    if resp.status_code == 429:
        print("[ERROR] OpenSky rate limit reached (HTTP 429). Try again in a few minutes.")
        return []
    if resp.status_code != 200:
        print(f"[ERROR] OpenSky returned HTTP {resp.status_code}: {resp.text[:200]}")
        return []

    data = resp.json()

    # data structure:
    # {
    #   "time": 1763227224,
    #   "states": [
    #       [ icao24, callsign, origin_country, time_position, last_contact,
    #         longitude, latitude, baro_altitude, on_ground, velocity,
    #         true_track, vertical_rate, sensors, geo_altitude,
    #         squawk, spi, position_source ],
    #       ...
    #   ]
    # }

    if not data or "states" not in data or data["states"] is None:
        print("[INFO] No flights returned in this area.")
        return []

    states = data["states"]
    flights = []

    for s in states:
        # Be defensive: some elements can be None
        flight = {
            "icao24": s[0],
            "callsign": (s[1] or "").strip(),
            "origin_country": s[2],
            "time_position": s[3],
            "last_contact": s[4],
            "longitude": s[5],
            "latitude": s[6],
            "baro_altitude": s[7],
            "on_ground": s[8],
            "velocity_mps": s[9],
            "true_track_deg": s[10],
            "vertical_rate_mps": s[11],
            "geo_altitude": s[13],
            "squawk": s[14],
            "spi": s[15],
            "position_source": s[16],
        }
        flights.append(flight)

    return flights


def pretty_time(unix_ts: int | None) -> str:
    """Convert Unix timestamp to readable string."""
    if unix_ts is None:
        return "N/A"
    return datetime.utcfromtimestamp(unix_ts).strftime("%Y-%m-%d %H:%M:%S UTC")


if __name__ == "__main__":
    print("Calling OpenSky…")
    flights = fetch_flights(MIN_LAT, MAX_LAT, MIN_LON, MAX_LON)

    print(f"\nTotal flights in box: {len(flights)}\n")

    # Show first 5 flights as a simple preview
    for f in flights[:5]:
        print("===================================")
        print(f"Callsign      : {f['callsign'] or '(unknown)'}")
        print(f"ICAO24        : {f['icao24']}")
        print(f"Country       : {f['origin_country']}")
        print(f"Position time : {pretty_time(f['time_position'])}")
        print(f"Last contact  : {pretty_time(f['last_contact'])}")
        print(f"Location      : lat={f['latitude']}  lon={f['longitude']}")
        print(f"Altitude (m)  : {f['geo_altitude']}")
        print(f"On ground?    : {f['on_ground']}")
        print(f"Speed (m/s)   : {f['velocity_mps']}")
        print(f"Heading (deg) : {f['true_track_deg']}")
        print(f"Vertical rate : {f['vertical_rate_mps']} m/s")
