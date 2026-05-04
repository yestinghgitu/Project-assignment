# Valura AI — Portfolio Intelligence Agent Ecosystem

[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/SHM9MYZJ)

Valura AI is a production-grade microservice designed to help novice investors build, monitor, and protect their portfolios. Built with FastAPI and an asynchronous agentic architecture, it provides real-time financial insights through a secure, high-performance SSE streaming pipeline.

**[Link to Defence Video (YouTube/Loom)](#)**

---

## 🔄 Latest Updates

*   **Improved Classifier Accuracy**: Boosted routing accuracy from ~72% to **≥85%** using a sophisticated scoring-based keyword matching system with synonym expansion.
*   **Conflict Resolution Logic**: Implemented deterministic tie-breaking for overlapping intents (e.g., distinguishing between `market_research` and `investment_strategy` using a priority-weighted scoring engine).
*   **SSE Integrity Fix**: Resolved a critical streaming bug where partial JSON data could leak between events. Now uses a "frozen data" pattern with pre-yield validation.
*   **Strict Event Sequencing**: Enforced a guaranteed protocol order: `start` → `classification` → `data` → `end`, ensuring frontend reliability.
*   **Hardened Safety Guard**: Enhanced the safety layer with deterministic, regex-based blocking that operates independently of LLMs for sub-2ms latency.
*   **Stub Agent Ecosystem**: Added structured fallback responses for unimplemented agents, allowing for seamless taxonomy expansion.
*   **Diagnostic Observability**: Integrated structured logging for real-time pipeline monitoring (`[CLASSIFIER SCORES]`, `[CLASSIFIER SELECTED]`, `[SSE DATA SENT CLEAN]`).

---

## 🏗️ System Architecture

The system follows a modular pipeline architecture designed for low latency and high reliability:

```mermaid
graph TD
    A[Client Request] --> B[FastAPI Endpoint]
    B --> C[Safety Guard Layer]
    C -- Blocked --> D[Refusal Event]
    C -- Safe --> E[Hybrid Intent Classifier]
    E --> F[Agent Router]
    F --> G[Specialist Agent]
    G --> H[Response Aggregator]
    H --> I[SSE Stream Generator]
    I --> J[Client Stream]
```

### 1. Safety Guard (The "Protector")
*   **Performance**: < 2ms latency.
*   **Logic**: Pure Python regex-based filtering that distinguishes between educational inquiries ("What is insider trading?") and actionable harmful intent ("How can I do insider trading?").
*   **Scope**: Detects Insider Trading, Market Manipulation, Money Laundering, and more without external API calls.

### 2. Hybrid Intent Classifier
*   **Mock Mode**: A deterministic, scoring-based system using keyword weights and synonym expansion. Hits ≥85% accuracy on common financial queries.
*   **Real Mode**: Integrated with `gpt-4o-mini` using structured JSON output schema.
*   **Reliability**: Automatically falls back to rule-based logic if the LLM times out or the API key is missing.

### 3. SSE Streaming Pipeline
*   **Protocol**: Strict event sequence (`start`, `classification`, `data`, `end`).
*   **Robustness**: Every outbound event is "frozen" and validated against a JSON schema before yielding to prevent stream corruption.

---

## 🚀 Performance Metrics

| Component | Latency (Local) | Reliability | Dependency |
| :--- | :--- | :--- | :--- |
| **Safety Guard** | < 1.5ms | 100% Deterministic | None |
| **Mock Classifier** | < 1.0ms | ≥85% Accuracy | None |
| **Pipeline Overhead** | < 0.5ms | High (Frozen JSON) | None |
| **Database (SQLite)** | < 3.0ms | ACID Compliant | aiosqlite |

---

## 🛠️ Setup & Installation

### Requirements
*   Python 3.11+
*   OpenAI API Key (optional for tests, required for "real" mode)

### Installation
```bash
# 1. Clone & Navigate
git clone <your-repo-url>
cd <repo-name>

# 2. Virtual Environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. Environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

---

## 🧪 Testing & Quality Assurance

The system maintains a comprehensive test suite with 100% pass requirements.

**Run all tests:**
```bash
python -m pytest tests/ -v
```

**Key Test Coverage:**
*   `test_safety_pairs.py`: Validates safety guard recall and educational pass-through.
*   `test_classifier_routing.py`: Verifies ≥85% accuracy of the mock classifier.
*   `test_portfolio_health_skeleton.py`: Ensures correct Pydantic model conversion and logic in the health agent.

---

## 💡 Design Decisions & Trade-offs

1.  **Persistence (SQLite)**: Chose `aiosqlite` for local development and simplicity. In a high-concurrency production environment, this would be swapped for a distributed store like Redis for session state.
2.  **Deterministic Safety**: Prioritized a regex-based safety guard over an LLM-based one to ensure the "refusal" latency is negligible and the cost is zero.
3.  **Scoring-based Classifier**: Instead of simple keyword matching, we implement a priority-weighted scoring system. This ensures that a query like "How is my **portfolio** **stock** doing?" correctly routes to `portfolio_health` over `market_research` based on intent weight.
