# Travel Agent: Orchestrating an Intelligent, Context-Aware Travel Assistant

<div align="center">
  <img alt="LangGraph" src="https://img.shields.io/badge/LangGraph-Graph Agent-blue">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-SSE_Streaming-009688">
  <img alt="React" src="https://img.shields.io/badge/Vite_React-Premium_UI-61DAFB">
  <img alt="Groq" src="https://img.shields.io/badge/Groq_API-Kimi k2-f55036">
</div>
<br>

**Travel Agent** is anAgentic AI system built on the state-machine architecture of **LangGraph**. The system goes far beyond traditional Q&A chatbots by possessing Persistent Memory, Real-time Awareness, Multi-tool Chaining capabilities, and a strictly enforced Anti-Prompt Injection defense mechanism.

This project encompasses both a core LLM Backend API and a Web UI featuring a premium **Real-time Tracing Diagram**, allowing you to monitor the Agent's thought processes and tool actions with absolute transparency.
> Note: The data is mock data, not real data, so it might not be accurate to real-world scenarios.

---

## Key Architectural Features

### 1. Robust Guardrails & Anti-Prompt Injection
The system employs System Prompt encapsulation via XML blocks (e.g., `<anti_prompt_injection>`). The Agent will effortlessly detect and resolutely reject any jailbreak attempts, system overrides, or social engineering tactics (e.g., roleplaying as an admin).

### 2. Clarification Protocol
Engineered to **completely eliminate data hallucination**. If a user provides incomplete information (e.g., "Find me a travel ticket"), the graph controller automatically intercepts subsequent Tool Calling functions and requests the exact missing hyperparameters (Start, End, Budget) rather than hallucinating the query parameters.

### 3. Space-Time Awareness
Utilizes dynamic payload injection of the current timezone (UTC+7 Indochina Time) into the pre-prompt at every conversational Node. When encountering a prompt like *"Find me a trip for next weekend"*, the system leverages real-time awareness to convert it into an absolute date reference for the Tools.

### 4. Continuous Context Memory
A seamless integration between LangGraph's `MemorySaver` and Server-side `thread_id` identification. The Agent remembers context from 5 to 10 previous conversational turns. For instance, after successfully finding a hotel in "Hanoi", you can say *"Actually, change the destination to Da Nang"*, and parameters regarding the original budget and passenger count are fully inherited without needing to be restated.

### 5. Multi-tool Reason & Act Workflow
The Agent is inherently equipped with native Python toolsets:
- `search_flights(origin, destination)`: Searches for round-trip/one-way flights with formatted pricing.
- `search_hotels(city, max_price)`: Checks listings and handles price/rating filtration.
- `calculate_budget(total, expenses)`: A mathematical module to parse expenses and compute a budget statement.
The LLM intrinsically discovers how to chain these tools dynamically based on the complexity of the query.

---

## Tech Stack

- **AI Core:** LangChain, LangGraph, LLMs via Groq Cloud (Model: *kimi-k2-instruct-0905*).
- **Backend Server:** FastAPI, Uvicorn, ASGI Streaming, SSE (Server-Sent Events) to push trace logs (Thinking state, API Calls, JSON Data) in real-time.
- **Frontend / Client:** React 18, Vite, Hooks, Premium Vanilla CSS with a Dark mode Glassmorphism Split Layout design. Capable of rendering intricate execution flows mirroring a Control Plane UI.

---

## Project Structure

```text
lab4_agent/
├── agent.py                 # Graph nodes, StateGraph configuration, and Memory Compiler
├── api.py                   # FastAPI Engine acting as the SSE endpoint
├── tools.py                 # Tool Modules (Flights, Hotels, Calculator)
├── system_prompt.txt        # High-security LLM directives in raw format
├── run_tests.py             # Basic Auto-QA testing script (~5 Testcases) 
├── run_hard_tests.py        # Advanced Edge Cases testing script (~12 Testcases)
├── test_results.md          # Output Validation Logs for core functionality
├── hard_test_results.md     # Output Validation Logs for hidden/advanced scenarios
└── frontend/                # Additional Web Application UI workspace
    ├── index.html
    ├── vite.config.ts
    └── src/
        ├── App.tsx          # Connection View for SSE Event Source Client 
        ├── index.css        # Global Color/Variable settings
        └── App.css          # Styling ruleset for Chat UI & Tracer Node Animations
```

---

## Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/baeGil/_lab_4.git
```

### 2. Backend Setup
Create your Python virtual environment, activate it, and install dependencies:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
> **Important**: Copy `.env.example` to `.env` and configure your `GROQ_API_KEY` and `GROQ_MODEL_ID`.

Start the FastAPI Server (Defaults to Port 8000):
```bash
uvicorn api:app --reload
```

### 3. Frontend Setup
Node.js is required on your system:
```bash
cd frontend
npm install
npm run dev
```
The application will securely launch the web UI at `http://localhost:5173`.

---

## Academic Testing Suite & QA
As a project emphasizing reliability, it is fortified by a Hard Test Framework assessing various edge cases and blind spots. You can manually run the test suites by executing:
- `python run_tests.py`
- `python run_hard_tests.py`

**Detailed Evaluation Reports:**
1. [test_results.md](./test_results.md) *(100% Pass rate on core functionality scenarios)*
2. [hard_test_results.md](./hard_test_results.md) *(100% Pass rate on malicious prompt injections, routing mismatches, multi-turn state-forgetfulness, etc.)*

---
*Developed as a Modular AI Agent Architecture Demonstration.*
