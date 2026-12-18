# Real-Time Gemini Agentic Workflows

Three standalone, real-time agentic workflows built with the **Google GenAI SDK** (`gemini-3.5-flash-lite` & `gemini-3.1-flash-lite`, with automatic fallback), live token streaming, programmatic gates, and real-time tools.

## Workflows Included

| File | Pattern | Real-Time Use Cases |
| :--- | :--- | :--- |
| `prompt_chaining.py` | **Prompt Chaining** | Outline -> Gate -> Draft -> Gate -> Stream Translation/Transform (Smart Water Bottle example) |
| `routing.py` | **Routing** | Live Operations & Customer Triage Desk (`live_billing_math`, `live_web_or_docs`, `urgent_escalation`, `general_fast_stream`) |
| `orchestrator_workers.py` | **Orchestrator-Workers** | Dynamic Subtask Planning -> Parallel Workers -> Streamed Plan (Weekend Trip & Budget example) |
| `gemini_client.py` | **Shared Core + Tools** | Gemini client, live streaming, JSON schema mode, `calculate`, `get_current_time`, `search_knowledge`, `save_memory`, `recall_memory`, `fetch_webpage`, `read_local_file` |

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure your API key (never commit `.env` to GitHub—it is already in `.gitignore`):
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set `GEMINI_API_KEY=...`.

## Run Each Workflow Standalone

```bash
python prompt_chaining.py
python routing.py
python orchestrator_workers.py
```

Each script lets you pick a real-time example or type your own prompt/URL/input.

## Run Tests

```bash
python -m unittest discover -s tests -v
```
