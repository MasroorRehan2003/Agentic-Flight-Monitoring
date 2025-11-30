Flight Safety Agentic System
Agentic Assignment 4 — FAST NUCES

Developed by Masroor Bin Rehan (21i-1707), Section AI-B
Submitted to Sir Usman Imtiaz

 Project Overview

This project implements an Agentic Flight Safety System using:

FastAPI (MCP Server) — Exposes the tools /flights and /alerts

OpenSky API (mocked for assignment) — Provides aircraft snapshots

Groq Llama-3.1 Model — Powers the reasoning and agentic behaviour

Streamlit Dashboard — Provides a complete frontend interface

* Two AI Agents

 Traveler Safety Agent

* Operations Analyst Agent (Ops Agent)

The system ingests flight data, produces overspeed alerts, and uses LLM-style reasoning to provide summaries, safety analysis, pattern detection, and natural-language answers.

*  Features
 1. FastAPI MCP Server

/flights → returns flight data (callsign, icao24, lat, lon, velocity)

/alerts → returns overspeed alerts

/health → server status check

 2. Traveler Safety Agent

Natural language queries

Uses MCP tools automatically

Answers questions like:

“show me overspeed alerts in region1”

“how many flights are active?”

“which planes are the fastest?”

 3. Operations Analyst Agent (OpsAgent)

Region-wide analytics

Pattern detection

Nearby aircraft risk checker

Safety recommendations

 4. Streamlit UI Dashboard

MCP health monitoring

Flights table, alerts table

Tabs for both agents

Buttons to refresh and regenerate summaries

Fully interactive & visually organised

 Project Structure
Agentic-Ass/
│
├── agent.py              # Traveler Agent (Groq-powered)
├── ops_agent.py          # Operations Analyst Agent
├── mcp_server.py         # FastAPI MCP server
├── streamlit_app.py      # Full frontend UI
│
├── data/
│   └── region1_snapshot.json   # Mock OpenSky feed
│
├── .venv/                # Virtual environment
├── README.md             # This file
└── requirements.txt      # Dependencies

 Installation & Setup
1️ Create Virtual Environment
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate         # Windows

2️ Install Dependencies
pip install -r requirements.txt

3️ Set your Groq API Key
set GROQ_API_KEY=your_key_here

4️ Run MCP Server
uvicorn mcp_server:app --reload


Server starts on:

http://127.0.0.1:8000

5️ Run Streamlit UI
streamlit run streamlit_app.py


Dashboard opens at:

http://127.0.0.1:8501

 Using Traveler Safety Agent

Example questions from UI:

show me overspeed alerts in region1
how many flights are in the region?
which aircraft are flying the fastest?


The agent will:

call MCP tools

compile context

use Groq Llama-3.1 to interpret

respond in human-readable text

🛠 Using Operations Analyst Agent
Features

Region summary

Safety issue detection

Pattern extraction

Nearby aircraft problem detection

Example queries:

Check risks around DAL2985
Generate region summary

🧪 Testing MCP Endpoints

Open in browser:

http://127.0.0.1:8000/flights?region=region1
http://127.0.0.1:8000/alerts?region=region1
http://127.0.0.1:8000/health


Everything should return valid JSON.



🤝 Credits

Masroor Bin Rehan (21i-1707)

FAST NUCES, Department of AI

Assignment 4 — Agentic Systems

Supervised by Sir Usman Imtiaz