import os
import json
import requests
from groq import Groq
from textwrap import dedent

MCP_BASE_URL = "http://127.0.0.1:8000"


def fetch_flights(region: str):
    url = f"{MCP_BASE_URL}/flights"
    r = requests.get(url, params={"region": region}, timeout=10)
    r.raise_for_status()
    return r.json()          # <-- Already Python list, no json.loads()


def fetch_alerts(region: str):
    url = f"{MCP_BASE_URL}/alerts"
    r = requests.get(url, params={"region": region}, timeout=10)
    r.raise_for_status()
    return r.json()          # <-- Already Python list, no json.loads()


class OpsAnalystAgent:

    def __init__(self, model: str = "llama-3.1-8b-instant"):
        api = os.getenv("GROQ_API_KEY")
        if not api:
            raise RuntimeError("Please set GROQ_API_KEY")

        self.client = Groq(api_key=api)
        self.model = model

    # -------------------------------------------------------
    # REGION SUMMARY
    # -------------------------------------------------------
    def analyze_region(self, region: str):
        flights = fetch_flights(region)
        alerts = fetch_alerts(region)

        context = {
            "region": region,
            "num_flights": len(flights),
            "num_alerts": len(alerts),
            "sample_flights": flights[:25],
            "sample_alerts": alerts[:25],
        }

        system_prompt = dedent("""
        You are an aviation operations analyst.

        Provide:
        - Summary of traffic
        - Safety issues
        - Pattern detection
        - Recommendations
        """)

        user_prompt = f"""
        Region: {region}

        JSON data:
        {json.dumps(context, indent=2)}
        """

        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )

        return completion.choices[0].message.content.strip()

    # -------------------------------------------------------
    # NEARBY TRAFFIC CHECKER
    # -------------------------------------------------------
    def check_nearby_problems(self, callsign: str, region: str):
        flights = fetch_flights(region)
        alerts = fetch_alerts(region)

        context = {
            "target_callsign": callsign,
            "flights": flights[:50],   # reduce payload
            "alerts": alerts[:50]
        }

        system_prompt = dedent("""
        You are an operations risk-check agent.

        Identify:
        - The target aircraft
        - Any nearby aircraft (within ~100km based on lat/lon)
        - Any safety alerts related to them
        """)

        user_prompt = json.dumps(context, indent=2)

        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )

        return completion.choices[0].message.content.strip()
