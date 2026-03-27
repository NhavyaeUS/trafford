<div align="center">
  <img src="https://raw.githubusercontent.com/NeevCloudAI/fourbugs/main/frontend/public/favicon.svg" width="100" />
  <br/>
  <h1>GoalMind</h1>
  <p><strong>An Autonomous, Multi-Agent AI Research Workforce</strong></p>
  <p>
    <img src="https://img.shields.io/badge/Gemini%202.5%20Flash-powered-blue?style=flat-square&logo=google" />
    <img src="https://img.shields.io/badge/FastAPI-backend-009688?style=flat-square&logo=fastapi" />
    <img src="https://img.shields.io/badge/React%2019-frontend-61DAFB?style=flat-square&logo=react" />
    <img src="https://img.shields.io/badge/Tavily-web%20search-orange?style=flat-square" />
    <img src="https://img.shields.io/badge/SSE-real--time-blueviolet?style=flat-square" />
  </p>
</div>

---

## 🚀 What is GoalMind?

**GoalMind** is a fully autonomous AI workforce that transforms any high-level life or business goal into a deeply researched, mathematically objective business intelligence report — delivered in real time, directly in the browser.

It doesn't just answer questions. It **thinks**, **debates**, **searches the live web**, and **disagrees with itself** before issuing a final verdict.

---

## ✨ The Problem We Solve

Most AI tools are yes-men. They echo what you want to hear, fabricate confident-sounding statistics, and deliver generic advice wrapped in authoritative tone. There is no self-correction, no adversarial stress-test, and no grounding in real-world data.

**GoalMind breaks this pattern entirely.**

---

## 🧠 How It Works — The 4-Phase Pipeline

GoalMind operates as a sequenced, real-time multi-agent system. Every step is streamed live to the UI via Server-Sent Events (SSE).

```
┌────────────────────────────────────────────────────────┐
│  PHASE 0  │  Tree-of-Thought Strategy Selection        │
│           │  3 Strategies Generated → AI Evaluates →   │
│           │  Optimal Strategy Chosen with Rationale    │
├───────────┼────────────────────────────────────────────┤
│  PHASE 1  │  Goal Decomposition (Strategy-Guided)      │
│           │  Goal → 4 Specific, Sequential Subtasks    │
├───────────┼────────────────────────────────────────────┤
│  PHASE 2  │  Autonomous Execution                      │
│           │  Per Subtask: Tavily Web Search →          │
│           │  Gemini Analysis → Structured Findings     │
├───────────┼────────────────────────────────────────────┤
│  PHASE 3  │  4-Agent Adversarial Debate                │
│           │  Optimist + Skeptic + Risk Analyst →       │
│           │  Run in Parallel → Judge Issues Verdict    │
└────────────────────────────────────────────────────────┘
```

### 🌿 Phase 0: Tree-of-Thought Strategy Selection
The **Strategist Agent** generates 3 planning frameworks (`Market-First`, `Risk-First`, `Execution-First`) and scores each on **Relevance**, **Completeness**, and **Actionability** before selecting the optimal one. This prevents the common failure mode of tackling a goal with the wrong mental model.

### 🔬 Phase 1: Strategy-Guided Decomposition
The **Decomposer Agent** breaks the goal into exactly 4 sequential, non-generic subtasks — each tailored to the chosen strategy's priority areas and each accompanied by a live web search query.

### 🌐 Phase 2: Parallel Execution with Live Data
The **Executor Agent** processes each subtask in sequence, building on previous findings. It fetches **real-time data from the web via Tavily**, then uses Gemini to synthesize `key_findings`, `metrics`, `analysis`, and an `actionable recommendation` per subtask.

### ⚔️ Phase 3: Adversarial Agent Debate
Three specialist agents run **concurrently**:
- 🟢 **Optimist** — Argues the strongest case *for* proceeding
- 🔴 **Skeptic** — Argues the strongest case *against*
- 🟡 **Risk Analyst** — Surfaces hidden execution risks

A fourth **Judge Agent** then arbitrates all three arguments and issues the final **GO / NO-GO / Proceed with Caution** verdict with full reasoning.

---

## 🎥 Live Demo

> A raw, unedited glimpse into GoalMind's autonomous engine spinning up and executing a complete research run.

<video src="assets/Screen Recording 2026-03-26 at 3.mp4" controls="controls" muted="muted" style="max-height:640px; min-height: 200px">
  Your browser does not support the video tag.
</video>

---

## ⚡ Key Technical Innovations

### 1. Fault-Tolerant API Key Rotation
GoalMind uses a **round-robin API key rotater** across up to 4 Gemini keys with automatic fallback. This allows the system to absorb rate-limit pressure natively on free tiers, enabling heavy multi-agent workloads without paid infrastructure.

### 2. Robust JSON Auto-Repair
Every LLM response passes through a custom **auto-repair parser** that handles malformed JSON, truncated outputs, and escaped markdown — ensuring zero-crash execution even when the model deviates from its structured output contract.

### 3. SSE-Natives Real-Time Streaming
The backend yields every agent event as an **SSE stream** — subtask starts, debate agent completions, strategy evaluations, and final verdicts all push live to the frontend with zero polling.

### 4. Concurrent Verdict + Debate via asyncio
The final phase runs the traditional structured verdict *in parallel* with the 4-agent debate using `asyncio.gather` + an `asyncio.Queue` — ensuring neither pipeline blocks the other, and SSE events from both paths are interleaved correctly.

### 5. Prompt Strength Scoring System (Gravity Pillars)
The frontend's **PromptStrengthMeter** provides real-time heuristic feedback on goal quality before submission, scoring across dimensions like specificity, scope, and timeframe using `useMemo`.

### 6. Exportable PDF Report
Every completed research session can be exported as a **branded PDF** via `jspdf` + `html2canvas`, permanently capturing the executive summary, debate transcript, and final verdict.

---

## 🏗️ Architecture

```
fourbugs/
├── backend/
│   └── app/
│       ├── main.py                # FastAPI app, SSE endpoint /api/agent/run
│       ├── config.py              # Pydantic settings (env vars)
│       ├── schemas.py             # Pydantic models for all data contracts
│       ├── agents/
│       │   ├── strategist.py      # Phase 0: generate & evaluate strategies
│       │   ├── decomposer.py      # Phase 1: goal → subtask definitions
│       │   ├── executor.py        # Phase 2: web search + LLM analysis
│       │   ├── verdict_debate.py  # Phase 3: Optimist/Skeptic/Risk/Judge
│       │   └── orchestrator.py    # Master SSE event generator (all phases)
│       └── tools/
│           ├── gemini_client.py   # Gemini API caller w/ key rotation & JSON repair
│           └── tavily_tool.py     # Tavily web search wrapper
└── frontend/
    └── src/
        ├── App.jsx                # Root layout & state machine
        ├── hooks/
        │   └── useAgent.js        # SSE client hook, dispatches all agent events
        ├── services/
        │   └── agentService.js    # EventSource connection management
        └── components/
            ├── GoalInput.jsx      # Goal entry with ContextBooster suggestions
            ├── PromptStrengthMeter.jsx  # Real-time goal quality heuristic
            ├── ContextBooster.jsx # Pre-fills goal with richer context
            ├── StrategyPanel.jsx  # Animated Tree-of-Thought strategy display
            ├── AgentTrace.jsx     # Live subtask execution trace
            ├── SubtaskCard.jsx    # Per-subtask findings card
            ├── TraceItem.jsx      # Individual trace log item
            ├── DebateCard.jsx     # Renders Optimist/Skeptic/Risk/Judge debate
            ├── VerdictBanner.jsx  # Final GO/NO-GO verdict badge
            ├── ResultPanel.jsx    # Consolidated analysis panel
            └── PDFExport.jsx      # PDF report export button
```

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend Framework | React 19 + Vite 8 |
| Styling | TailwindCSS 3 (glassmorphic dark UI) |
| PDF Export | jsPDF + html2canvas |
| Backend Framework | FastAPI + Python 3.9+ |
| Real-Time Transport | Server-Sent Events (SSE) |
| Agent Intelligence | `gemini-2.5-flash` (Google AI) |
| Live Web Search | Tavily API |
| Data Validation | Pydantic v2 |

---

## ⚙️ Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- A Gemini API Key ([get one free](https://aistudio.google.com/))
- A Tavily API Key ([get one free](https://tavily.com/))

### 1. Configure the Brain

Create `backend/.env`:
```env
GEMINI_API_KEY=your_primary_key
GEMINI_API_KEY_2=your_second_key      # optional, for rate-limit rotation
GEMINI_API_KEY_3=your_third_key       # optional
GEMINI_API_KEY_4=your_fourth_key      # optional
TAVILY_API_KEY=your_tavily_key
FRONTEND_URL=http://localhost:5173
```

### 2. Launch the Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Launch the Frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Open GoalMind
Navigate to **[http://localhost:5173](http://localhost:5173)**, type any meaningful life or business goal, and watch the agents go to work.

---

## 💡 Example Goals to Try

- `"Should I quit my job and build a SaaS product targeting indie developers in 2025?"`
- `"Analyze the viability of launching a premium coffee brand in tier-2 Indian cities"`
- `"Is building an AI-powered legal document reviewer a viable B2B startup in Europe?"`
- `"Should I pivot my EdTech startup from B2C to B2B enterprise sales?"`

---

## 🌟 Unique Selling Propositions

| USP | Detail |
|---|---|
| **Adversarial Self-Debate** | Forces agents to argue against each other before committing to a verdict — eliminates AI hallucination and "yes-man" bias |
| **Tree-of-Thought Planning** | Evaluates and selects the optimal reasoning strategy *before* decomposing work — not just chain-of-thought |
| **Live Web Grounding** | Every subtask is backed by real-time web search results, not just training data |
| **Fault-Tolerant by Design** | Round-robin key rotation + JSON auto-repair = production-grade reliability on free API tiers |
| **Real-Time Everything** | Every agent event — strategy selection, subtask progress, debate turns — streams live with zero page refresh |
| **Exportable Intelligence** | Full research sessions download as a PDF report, not a disappearing chat thread |

---

## 👥 Team

**Four Bugs** — Built with obsessive attention to detail for the Fastathon hackathon.

---

*GoalMind — Because every important decision deserves an AI workforce that disagrees with itself first.*
