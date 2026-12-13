# 🔎 AI Research Agent — multi-agent research assistant

![CI](https://github.com/viquialochis/ai-research-agent/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

An **autonomous agent** that researches a question with tools, and a **multi-agent team**
(planner → parallel sub-agents → synthesizer) that turns the findings into a cited report.

**Runs 100% free by default.** No API key, no tokens: the `mock` backend simulates a model,
`ollama` uses a local open-source model, and `anthropic` switches to Claude when you want it.

## What it demonstrates

| Concept | Where |
|---|---|
| ReAct agent loop (reason → act → observe) | [`agent.py`](research_agent/agent.py) |
| Tool use with schemas, error handling and sandboxing | [`tools.py`](research_agent/tools.py) |
| Multi-agent orchestration with parallel sub-agents | [`orchestrator.py`](research_agent/orchestrator.py) |
| Persistent memory (notes saved between runs) | `write_note` tool |
| Guardrails: step limit, path sandbox, safe calculator (no `eval`) | `agent.py`, `tools.py` |
| Model-agnostic backend: mock / Ollama / Claude | [`llm.py`](research_agent/llm.py) |

## Architecture

```mermaid
flowchart LR
    Q[Question] --> P[Planner]
    P --> A1[Sub-agent 1]
    P --> A2[Sub-agent 2]
    P --> A3[Sub-agent 3]
    A1 & A2 & A3 <--> T[(Tools: search, read, calculator, notes)]
    A1 & A2 & A3 --> S[Synthesizer]
    S --> R[Cited Markdown report]
```

## Quick start

```bash
git clone https://github.com/viquialochis/ai-research-agent && cd ai-research-agent
pip install -e ".[dev]"
python -m research_agent "AI agents" --trace          # multi-agent, free (mock)
python -m research_agent "What is MCP?" --single      # single agent
pytest -q
```

### Use a real model

```bash
# Free, local
ollama pull llama3.2 && LLM_PROVIDER=ollama python -m research_agent "RAG"

# Claude
pip install -e ".[claude]"
ant auth login            # or: export ANTHROPIC_API_KEY=...
LLM_PROVIDER=anthropic python -m research_agent "multi-agent systems"
```

Add your own `.md` files to `knowledge/` and the agent will research them.

## Design notes

- **JSON action protocol** instead of a vendor-specific tool API, so the same agent runs on any model.
- **Tools never raise**: errors return as observations so the agent can recover.
- **Sub-agents keep small contexts**: each one only sees its own sub-question, which is cheaper and more accurate.
- **Tests and CI run on the mock backend**: zero cost, deterministic.

## License
MIT
