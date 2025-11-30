import os
import json
import requests
import streamlit as st

from agent import FlightSafetyAgent
from ops_agent import OpsAnalystAgent

MCP_BASE_URL = "http://127.0.0.1:8000"


# ---------------------------
# Low-level MCP calls
# ---------------------------

def fetch_health():
    try:
        r = requests.get(f"{MCP_BASE_URL}/health", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@st.cache_data(ttl=10)
def fetch_flights(region: str):
    r = requests.get(f"{MCP_BASE_URL}/flights", params={"region": region}, timeout=10)
    r.raise_for_status()
    return r.json()


@st.cache_data(ttl=10)
def fetch_alerts(region: str):
    r = requests.get(f"{MCP_BASE_URL}/alerts", params={"region": region}, timeout=10)
    r.raise_for_status()
    return r.json()


# ---------------------------
# Main UI
# ---------------------------

def main():
    st.set_page_config(
        page_title="Flight Safety Agentic UI",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("🛫 Flight Safety Agentic Dashboard")
    st.write(
        "This UI talks to your **FastAPI MCP server** and your **Groq-powered agents** "
        "to analyze flight safety in a region."
    )

    # ------------- SIDEBAR -------------
    st.sidebar.header("⚙️ Settings")

    region = st.sidebar.text_input("Region ID", value="region1")
    st.sidebar.markdown("---")

    # MCP Health
    st.sidebar.subheader("MCP Server Health")
    health = fetch_health()
    if health.get("status") == "ok":
        st.sidebar.success("MCP OK ✅")
    else:
        st.sidebar.error("MCP Problem ❌")
        st.sidebar.caption(json.dumps(health, indent=2))

    # Groq key check
    groq_key_set = bool(os.getenv("GROQ_API_KEY"))
    st.sidebar.subheader("Groq API")
    if groq_key_set:
        st.sidebar.success("GROQ_API_KEY set ✅")
    else:
        st.sidebar.error("GROQ_API_KEY missing ❌")
        st.sidebar.caption("Set it in your terminal before running Streamlit.")

    st.sidebar.markdown("---")
    st.sidebar.caption("Tip: data is cached ~10s. Click 'Refresh' buttons to reload.")

    # ------------- TABS -------------
    tab_dash, tab_agent, tab_ops = st.tabs(["📊 Dashboard", "🧠 Traveler Agent", "🛠 Ops Analyst"])

    # ==========================
    # TAB 1: DASHBOARD
    # ==========================
    with tab_dash:
        st.subheader(f"Region overview – `{region}`")

        col1, col2, col3 = st.columns([1, 1, 2])

        with col1:
            if st.button("🔄 Refresh Flights"):
                fetch_flights.clear()
            try:
                flights = fetch_flights(region)
                st.metric("Active Flights", len(flights))
            except Exception as e:
                st.error(f"Error loading flights: {e}")
                flights = []

        with col2:
            if st.button("🔄 Refresh Alerts"):
                fetch_alerts.clear()
            try:
                alerts = fetch_alerts(region)
                st.metric("Overspeed Alerts", len(alerts))
            except Exception as e:
                st.error(f"Error loading alerts: {e}")
                alerts = []

        with col3:
            st.markdown("##### Quick JSON snapshot")
            snapshot = {
                "region": region,
                "num_flights": len(flights),
                "num_alerts": len(alerts),
            }
            st.json(snapshot)

        st.markdown("---")

        # Flights table
        st.markdown("### ✈️ Flights")
        if flights:
            simple_flights = [
                {
                    "callsign": f.get("callsign"),
                    "icao24": f.get("icao24"),
                    "lat": f.get("lat") or f.get("latitude"),
                    "lon": f.get("lon") or f.get("longitude"),
                    "velocity": f.get("velocity"),
                }
                for f in flights
            ]
            st.dataframe(
                simple_flights,
                width="stretch",
                hide_index=True
            )
        else:
            st.info("No flights data (or MCP error).")

        # Alerts table
        st.markdown("### ⚠️ Overspeed Alerts")
        if alerts:
            st.dataframe(
                alerts,
                width="stretch",
                hide_index=True
            )
        else:
            st.info("No alerts (or MCP error).")

    # ==========================
    # TAB 2: TRAVELER AGENT
    # ==========================
    with tab_agent:
        st.subheader("🧠 Traveler Safety Agent")
        st.write(
            "Ask natural language questions like:\n"
            "- *show me overspeed alerts in region1*\n"
            "- *how many flights are in this region?*\n"
            "- *which aircraft have very high speed?*"
        )

        question = st.text_area("Your question", height=100, key="traveler_question")

        if st.button("Ask Agent", type="primary"):
            if not groq_key_set:
                st.error("GROQ_API_KEY is not set. Cannot call Groq.")
            elif not question.strip():
                st.warning("Please type a question first.")
            else:
                with st.spinner("Thinking..."):
                    try:
                        agent = FlightSafetyAgent(region=region)
                        answer = agent.answer(question)
                        st.markdown("#### Agent Response")
                        st.write(answer)
                    except Exception as e:
                        st.error(f"Agent error: {e}")

    # ==========================
    # TAB 3: OPS ANALYST AGENT
    # ==========================
    with tab_ops:
        st.subheader("🛠 Operations Analyst Agent")
        st.write("This agent focuses on analytics and pattern detection.")

        ops_agent = OpsAnalystAgent()

        # --- Region Summary ---
        st.markdown("#### Region Safety Summary")
        if st.button("Generate Region Summary"):
            with st.spinner("Analyzing region..."):
                try:
                    summary = ops_agent.analyze_region(region)
                    st.markdown("##### Summary")
                    st.write(summary)
                except Exception as e:
                    st.error(f"Ops agent error: {e}")

        st.markdown("---")

        # --- Nearby problem checker ---
        st.markdown("#### Check Nearby Aircraft")
        callsign = st.text_input("Enter a callsign", key="ops_callsign")

        if st.button("Check Nearby Problems"):
            if not callsign.strip():
                st.warning("Please type a callsign.")
            else:
                with st.spinner("Checking nearby..."):
                    try:
                        result = ops_agent.check_nearby_problems(callsign.strip(), region)
                        st.markdown("##### Result")
                        st.write(result)
                    except Exception as e:
                        st.error(f"Ops agent error: {e}")


if __name__ == "__main__":
    main()
