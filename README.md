# Customer Support Agent (Graph Workflow)

A graph-based AI customer support agent for a shipping company, built using the **Google Agent Development Kit (ADK) 2.0**.

This project implements an intelligent router pattern that automatically classifies incoming user messages, identifies whether they are related to shipping services (rates, tracking, delivery, returns), and dynamically routes them to the correct handler node.

## Graph Architecture

The workflow routes user requests through a directed acyclic graph (DAG) consisting of the following nodes:

1. **`START`**: The entry point of the workflow.
2. **`save_query`**: A python function node that captures the user input and stores the raw query string in the session state under `user_query`.
3. **`classifier`**: An `LlmAgent` node running in `single_turn` mode with a structured Pydantic `output_schema` (`Classification`). It evaluates if the query is shipping-related.
4. **`route_query`**: A router function node that evaluates the classifier's output and determines the edge route (`"shipping"` or `"unrelated"`).
5. **`shipping_faq_agent` / `decline_agent`**: Sub-agents running in `single_turn` mode that either answer the shipping FAQ question or politely decline to answer unrelated queries.

```mermaid
graph TD
    START --> save_query
    save_query --> classifier
    classifier --> route_query
    route_query -- "shipping" --> shipping_faq_agent
    route_query -- "unrelated" --> decline_agent
    
    style START fill:#f9f,stroke:#333,stroke-width:2px
    style shipping_faq_agent fill:#d4edda,stroke:#28a745,stroke-width:2px
    style decline_agent fill:#f8d7da,stroke:#dc3545,stroke-width:2px
```

## Project Structure

```
customer-support-agent/
├── app/                        # Core agent code
│   ├── agent.py                # Main agent graph & nodes logic
│   ├── fast_api_app.py        # FastAPI Backend server
│   └── app_utils/             # App utilities and helpers
├── tests/                      # Unit and integration tests
├── test_agent.py               # Local testing script (no GCP required)
├── GEMINI.md                   # AI-assisted development guide
└── pyproject.toml              # Project dependencies
```

## Requirements

Before you begin, ensure you have:
- **uv**: Python package manager - [Install](https://docs.astral.sh/uv/getting-started/installation/)
- **agents-cli**: Agents CLI - Install with `uv tool install google-agents-cli`

## Setup & Local Development

1. Install project dependencies:
   ```bash
   agents-cli install
   ```

2. Configure your environment variables in `.env`:
   - Copy `.env.example` to `.env`.
   - Add your Gemini API key:
     ```env
     GEMINI_API_KEY=your_gemini_api_key_here
     ```

## Local Testing

You can run the built-in local execution script to test both branches of the routing graph (shipping query and unrelated coding query):

```bash
uv run python test_agent.py
```

### Running the Web Playground
To run the interactive web-based playground:
```bash
agents-cli playground
```

## Commands Reference

| Command | Description |
|---------|-------------|
| `agents-cli install` | Install dependencies using uv |
| `agents-cli playground` | Launch local development environment |
| `agents-cli lint` | Run code quality and type checks (ruff, codespell, ty) |
| `uv run pytest tests/` | Run unit and integration tests |

## A2A Inspector
This agent supports the [A2A Protocol](https://a2a-protocol.org/). You can run the FastAPI app and inspect interoperability using the [A2A Inspector](https://github.com/a2aproject/a2a-inspector).
