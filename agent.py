import os
import requests
import json
from textwrap import dedent
from groq import Groq
from ops_agent import OpsAnalystAgent


MCP_BASE_URL = "http://127.0.0.1:8000"


def tool_list_flights(region: str = "region1"):
    url = f"{MCP_BASE_URL}/flights"
    resp = requests.get(url, params={"region": region}, timeout=10)
    resp.raise_for_status()
    return resp.json()


def tool_list_alerts(region: str = "region1"):
    url = f"{MCP_BASE_URL}/alerts"
    resp = requests.get(url, params={"region": region}, timeout=10)
    resp.raise_for_status()
    return resp.json()


class FlightSafetyAgent:
    def __init__(self, region: str = "region1", model: str = "llama-3.1-8b-instant"):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("Please set GROQ_API_KEY in your environment.")

        self.client = Groq(api_key=api_key)
        self.region = region
        self.model = model
        self.ops_agent = OpsAnalystAgent()

    def answer(self, question: str) -> str:

        want_alerts = any(word in question.lower() for word in ["alert", "overspeed", "safety"])
        want_flights = any(word in question.lower() for word in ["flight", "plane", "callsign"])

        flights_data = []
        alerts_data = []

        if want_flights or not want_alerts:
            try:
                flights_data = tool_list_flights(self.region)
            except Exception as e:
                flights_data = []
                print("Error calling /flights:", e)

        if want_alerts or not want_flights:
            try:
                alerts_data = tool_list_alerts(self.region)
            except Exception as e:
                alerts_data = []
                print("Error calling /alerts:", e)

        context = {
            "region": self.region,
            "num_flights": len(flights_data),
            "num_alerts": len(alerts_data),
            "sample_flights": flights_data[:30],
            "sample_alerts": alerts_data[:50],
        }

        system_prompt = dedent(f"""
        You are a flight safety analysis agent.

        You are given:
        - A list of flights (callsign, icao24, lat, lon, velocity).
        - A list of overspeed alerts.

        TASK:
        - Use ONLY the provided JSON data to answer the user's question.
        - If a detail is missing, say it's not available.
        - Use bullet points when listing items.
        """)

        user_prompt = dedent(f"""
        User question:
        {question}

        Region: {self.region}

        JSON context:
        {json.dumps(context, indent=2)}
        """)

        chat_completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )

        return chat_completion.choices[0].message.content.strip()
