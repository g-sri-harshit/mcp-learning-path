# MCP Learning Path Generator

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-State%20Graphs-green.svg)](https://www.langchain.com/langgraph)
[![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-orange.svg)](https://ai.google.dev/)
[![MCP](https://img.shields.io/badge/MCP-Model%20Context%20Protocol-purple.svg)](https://modelcontextprotocol.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-style multi-agent AI application for generating personalized learning paths using Streamlit, LangGraph, Gemini, and MCP servers.

## Project Overview

This repository demonstrates how a single-agent application can evolve into a modular multi-agent system without changing the end-user experience. The application accepts a learning goal, orchestrates specialized agents to plan, research, and store learning content, and exposes the experience through a simple Streamlit interface.

## Problem Statement

Building a useful AI learning assistant usually requires combining several capabilities:
- planning a curriculum,
- finding high-quality resources,
- persisting results in the right place,
- and keeping the experience simple for the user.

When these tasks are bundled into one monolithic flow, the system becomes harder to reason about, extend, and maintain.

## Motivation

The repository was designed to showcase how to structure an AI product around specialized agents while preserving the original user-facing behavior. It is suitable for technical interviews, portfolio demonstrations, and real-world prototyping.

## Solution Overview

The system now uses a centralized supervisor agent that coordinates the workflow through a LangGraph state graph. Each agent owns a single responsibility:
- PlannerAgent creates a structured weekly roadmap.
- ResearchAgent finds educational resources through MCP-connected tools.
- StorageAgent persists the merged output through a storage MCP tool.

## Features

- Streamlit-based conversational UI
- Gemini-powered planning and reasoning
- LangGraph-based multi-agent orchestration
- MCP tool discovery and dynamic integration
- YouTube resource lookup through MCP
- Google Drive persistence through MCP
- Async execution model for scalable orchestration
- Production-oriented documentation and repository hygiene

## Architecture

```mermaid
flowchart TD
    User[User] --> Streamlit[Streamlit UI]
    Streamlit --> Supervisor[Supervisor Agent]
    Supervisor --> Planner[Planner Agent]
    Supervisor --> Research[Research Agent]
    Supervisor --> Storage[Storage Agent]
    Research --> YouTube[YouTube MCP]
    Storage --> Drive[Google Drive MCP]
    YouTube --> Pipedream[Pipedream]
    Drive --> Pipedream
    Pipedream --> External[External APIs]
```

## Multi-Agent Design

The architecture is intentionally modular:
- The SupervisorAgent owns workflow orchestration.
- PlannerAgent focuses on roadmap generation.
- ResearchAgent focuses on content discovery.
- StorageAgent focuses on persistence.

This separation makes the system easier to debug, test, and evolve.

## MCP Architecture

The application uses the Model Context Protocol to connect the agents to external tools without hard-coding every integration.

Key concepts:
- Tool discovery at runtime
- Dynamic tool loading from MCP servers
- A unified interface for external services
- Better portability across tool providers

The current implementation leverages MCP for:
- YouTube resource discovery
- Google Drive persistence
- Optional additional tool integrations via Pipedream

## LangGraph Workflow

The workflow is built around LangGraph StateGraph and shared state. This gives the system a clear execution path while preserving information between nodes.

```mermaid
sequenceDiagram
    participant User
    participant Supervisor
    participant Planner
    participant Research
    participant Storage
    User->>Supervisor: User request
    Supervisor->>Planner: Create roadmap
    Planner-->>Supervisor: Structured JSON roadmap
    Supervisor->>Research: Enrich roadmap with resources
    Research-->>Supervisor: Topic/resource mapping
    Supervisor->>Storage: Persist merged result
    Storage-->>Supervisor: Success or failure
    Supervisor-->>User: Structured response
```

## Technology Stack

- Python 3.10+
- Streamlit
- LangGraph
- LangChain
- Google Gemini 2.5 Flash
- Model Context Protocol (MCP)
- MultiServerMCPClient
- Pipedream MCP integrations

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd learning-path-generator
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
   On Windows:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Project

Start the Streamlit app:

```bash
streamlit run app.py
```

The application will prompt for:
- Google API key
- YouTube MCP URL
- Optional Google Drive or Notion MCP URL
- A learning goal

## Folder Structure

```text
learning-path-generator/
├── app.py
├── prompt.py
├── utils.py
├── requirements.txt
├── agents/
│   ├── __init__.py
│   ├── planner_agent.py
│   ├── research_agent.py
│   ├── storage_agent.py
│   └── supervisor.py
├── docs/
│   ├── AGENTS.md
│   └── ARCHITECTURE.md
└── .github/
    ├── ISSUE_TEMPLATE/
    │   ├── bug_report.md
    │   └── feature_request.md
    ├── workflows/
    │   └── python.yml
    └── pull_request_template.md
```

## Agent Responsibilities

| Agent | Responsibility |
| --- | --- |
| PlannerAgent | Converts a user goal into a structured weekly roadmap in JSON format. |
| ResearchAgent | Uses MCP-discovered tools to find relevant learning resources such as YouTube videos. |
| StorageAgent | Merges roadmap and resources and attempts to persist the result through Google Drive MCP. |
| SupervisorAgent | Orchestrates the workflow using shared state and async execution. |

## Workflow

1. The user enters a learning goal in the Streamlit interface.
2. The SupervisorAgent starts the workflow.
3. PlannerAgent generates the roadmap.
4. ResearchAgent enriches the roadmap with resources.
5. StorageAgent persists the final output.
6. The final structured response is returned to the user.

## Industrial Use Cases

This architecture is useful for:
- enterprise learning copilots,
- onboarding assistants,
- research and knowledge synthesis systems,
- content curation pipelines,
- automated training workflow generation.

## Future Improvements

Planned enhancements include:
- EvaluationAgent for quality scoring
- ReflectionAgent for iterative refinement
- Conversation memory for contextual follow-ups
- Hybrid search for better retrieval quality
- Parallel agents for faster multi-step workflows
- Retry and observability layers for production resilience

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
