from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel
import requests
import json

app = FastAPI(title="Flight MCP Server", version="1.0")

# ---------------------------
# MODELS
# ---------------------------

class Flight(BaseModel):
    callsign: str
    icao24: str
    lat: float
    lon: float
    velocity: float

class Alert(BaseModel):
    region: str
    callsign: str
    icao24: str
    type: str
    message: str


# ---------------------------
# HELPERS
# ---------------------------

def fetch_snapshot(region: str):
    url = f"http://localhost:5678/webhook/region1"   # <-- FIXED

    print("FETCHING FROM:", url)

    try:
        response = requests.get(url, timeout=5)
        print("RAW RESPONSE:", response.text[:300])
        data = response.json()

        if isinstance(data, dict) and "states" in data:
            # Opensky-like JSON
            aircraft_list = []
            for item in data["states"]:
                aircraft_list.append({
                    "icao24": item[0],
                    "callsign": item[1],
                    "latitude": item[6],
                    "longitude": item[5],
                    "velocity": item[9],
                })
            return aircraft_list

        if isinstance(data, list):
            return data

        return []

    except Exception as e:
        print("Snapshot error:", e)
        return []



def build_alerts(aircraft, region: str):
    alerts = []

    for f in aircraft:
        velocity = f.get("velocity") or 0
        alt = f.get("baro_altitude")

        # Example alert rules:
        if velocity > 250:
            alerts.append(Alert(
                region=region,
                callsign=f.get("callsign") or "UNKNOWN",
                icao24=f.get("icao24"),
                type="OVERSPEED",
                message=f"Aircraft {f.get('callsign')} is exceeding safe speed!"
            ))

        if alt is not None and alt < 1000:
            alerts.append(Alert(
                region=region,
                callsign=f.get("callsign") or "UNKNOWN",
                icao24=f.get("icao24"),
                type="LOW_ALT",
                message=f"Aircraft {f.get('callsign')} is flying dangerously low!"
            ))

    return alerts


# ---------------------------
# ENDPOINTS
# ---------------------------

@app.get("/")
def root():
    return {"message": "MCP server running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/flights", response_model=list[Flight])
def list_flights(region: str = Query(...)):
    aircraft = fetch_snapshot(region)

    flights_out = [
        Flight(
            callsign=f.get("callsign") or "UNKNOWN",
            icao24=f.get("icao24"),
            lat=f.get("latitude"),
            lon=f.get("longitude"),
            velocity=f.get("velocity")
        )
        for f in aircraft
        if f.get("latitude") is not None and f.get("longitude") is not None
    ]

    return flights_out


@app.get("/flights/{callsign}", response_model=Flight)
def get_flight(callsign: str, region: str = Query(...)):
    aircraft = fetch_snapshot(region)

    for f in aircraft:
        if f.get("callsign") and f.get("callsign").strip() == callsign.strip():
            return Flight(
                callsign=f.get("callsign"),
                icao24=f.get("icao24"),
                lat=f.get("latitude"),
                lon=f.get("longitude"),
                velocity=f.get("velocity")
            )

    raise HTTPException(status_code=404, detail="Flight not found")


@app.get("/alerts", response_model=list[Alert])
def list_alerts(region: str = Query(...)):
    aircraft = fetch_snapshot(region)
    return build_alerts(aircraft, region)
