# AI Research Intelligence Platform

An **AI-powered research platform** that uses specialized AI agents to conduct structured research, verify findings, and generate business reports.

The platform combines **multi-agent orchestration**, external research tools, and real-time execution tracking to transform research objectives into actionable insights.

## Overview

AI Research Intelligence is a multi-agent system built with Python, FastAPI, and the OpenAI Agents SDK.

Users submit a research objective and select one or more output formats. The platform coordinates six specialized AI agents to plan the research, investigate different areas, verify findings, and produce a structured final research report.

The generated reports can be downloaded in Markdown, PDF, and PowerPoint formats. The application also provides real-time visibility into agent execution through Server-Sent Events (SSE).

## Demo

<p align="center">
  <img src="./screenshots/ai_research_intelligence_demo.gif" alt="AI Research Intelligence Platform Demo">
</p>

> AI Research Intelligence Platform demonstrates how specialized AI agents collaborate through deterministic orchestration to conduct structured research, verify findings, and generate actionable business reports in Markdown, PDF, and PowerPoint formats.

## Features

- **Multi-Agent Architecture:** Six specialized agents with clearly defined responsibilities.
- **Research Planning:** Breaks down research objectives into structured research tasks.
- **Parallel Research Execution:** Market, Technology, and Competition Research agents run concurrently.
- **External Research Tools:** Integrations with Tavily MCP and Hugging Face MCP.
- **Research Verification:** A dedicated agent assesses findings and sources and identifies gaps and limitations.
- **Real-Time Progress Tracking:** SSE streams agent execution updates to the frontend.
- **Multiple Report Formats:** Generate Markdown, PDF, and PowerPoint reports.
- **Temporary Report Storage:** Generated reports are made available for download through the application.

## Multi-Agent Workflow

![Multi-Agent Research System](screenshots/multi-agent-research-system.png)

The research workflow is coordinated by a **Python orchestrator** and consists of six specialized agents:

| Agent                       | Responsibility                                                                       | LLM          |
| --------------------------- | ------------------------------------------------------------------------------------ | ------------ |
| **Research Planner**        | Analyses the research objective and creates a structured research plan.              | `gpt-6-luna` |
| **Market Research**         | Investigates market trends, opportunities, and industry developments.                | `gpt-6-luna` |
| **Technology Research**     | Researches relevant technologies, innovations, and technical developments.           | `gpt-6-luna` |
| **Competition Research**    | Analyses competitors, market positioning, and the competitive landscape.             | `gpt-6-luna` |
| **Verification & Analysis** | Assesses research findings and sources, identifies gaps, and highlights limitations. | `gpt-6-luna` |
| **Report Writer**           | Consolidates the research findings into a structured final report.                   | `gpt-6-luna` |

All six agents are currently configured to use the same LLM, `gpt-6-luna`. Their responsibilities and instructions are specialized, while the underlying model remains consistent across the workflow.

### Execution Flow

1. The Research Planner analyses the objective and creates a research plan.
2. The Market, Technology, and Competition Research agents execute concurrently using `asyncio.TaskGroup`.
3. Their findings are aggregated and passed to the Verification & Analysis agent.
4. The verified findings are passed to the Report Writer.
5. The final report is generated in the formats requested by the user.
6. The generated documents are made available for download.

## Tracing and Observability

The platform uses the built-in tracing capabilities of the **OpenAI Agents SDK** to monitor and inspect agent executions.

Tracing provides visibility into:

- Agent execution and model interactions.
- Tool calls and their recorded inputs and outputs.
- Execution timing and status.
- Individual steps within agent workflows.

This enables debugging, execution analysis, and better visibility into how agents interact with external tools and complete their tasks.

![OpenAI Agents SDK Tracing](screenshots/agent_tracing_agents_sdk.png)

## Technology Stack

| Category                  | Technologies                             |
| ------------------------- | ---------------------------------------- |
| **Frontend**              | React, Vite, Tailwind CSS, Lucide React  |
| **Backend**               | Python, FastAPI, Pydantic                |
| **AI Agents Framework**   | OpenAI Agents SDK                        |
| **LLM**                   | OpenAI Models (`gpt-6-luna`)             |
| **Research Integrations** | Tavily MCP, Hugging Face MCP             |
| **Orchestration**         | Python, asyncio, asyncio.TaskGroup       |
| **Communication**         | REST API, Server-Sent Events (SSE), JSON |
| **Report Generation**     | Markdown, PDF, PowerPoint (PPTX)         |

## Project Structure

````text
ai_research_intelligence/
├── app/
│   ├── agents/                 # Six specialized AI agents
│   ├── api/
│   │   ├── routes/             # Research and health endpoints
│   │   ├── schemas/            # API request and response models
│   │   └── main.py             # FastAPI application
│   ├── core/
│   │   └── config.py           # Application and agent configuration
│   ├── orchestration/
│   │   └── orchestrator.py     # Multi-agent workflow orchestration
│   ├── schemas/                # Structured research data models
│   ├── services/               # Research application services
│   └── tools/
│       ├── mcp/                # Tavily and Hugging Face MCP integrations
│       └── report/             # Report generation and temporary storage
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/         # Reusable UI components
│       ├── lib/
│       ├── services/           # Research API and SSE integration
│       └── App.jsx             # Main application
├── screenshots/                # Project architecture and application visuals
├── scripts/
│   ├── agents/                 # Standalone scripts for running individual agents
│   ├── integrations/           # Manual MCP integration test scripts
│   └── orchestration/          # Standalone orchestrator execution script
├── tests/                      # API and report-generation tests
├── reports/                    # Temporary storage for generated reports
├── pyproject.toml              # Python project configuration and dependencies
└── README.md

## Directory Overview

| Directory                  | Description                                                                      |
| -------------------------- | -------------------------------------------------------------------------------- |
| `app/agents/`              | Six specialized AI agents responsible for the research workflow.                 |
| `app/api/`                 | FastAPI application, API routes, and request/response schemas.                   |
| `app/core/`                | Application configuration and environment settings.                              |
| `app/orchestration/`       | Coordinates agent execution and manages the multi-agent workflow.                |
| `app/schemas/`             | Pydantic models defining structured research plans, findings, and reports.       |
| `app/services/`            | Application services connecting the API with the research orchestrator.          |
| `app/tools/mcp/`           | MCP integrations with Tavily and Hugging Face.                                   |
| `app/tools/report/`        | Report generation, formatting, and temporary file storage.                       |
| `frontend/src/components/` | Reusable React UI components.                                                    |
| `frontend/src/services/`   | Frontend services responsible for backend API communication and SSE integration. |
| `tests/`                   | Automated tests for API functionality and report generation.                     |
| `screenshots/`             | Project architecture and application screenshots.                                |

## API Endpoints

| Method | Endpoint                           | Description                                                                                                   |
| ------ | ---------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `GET`  | `/health`                          | Returns the health status of the backend service.                                                             |
| `POST` | `/research`                        | Executes a research request and returns the final result as a JSON response.                                  |
| `POST` | `/research/stream`                 | Executes a research request and streams agent execution progress in real time using Server-Sent Events (SSE). |
| `GET`  | `/research/download/{id}/{format}` | Downloads a generated research report in the requested format.                                                |

> **Note:** The frontend uses `/research/stream` to receive real-time agent progress updates and retrieve the final research results. The standard `/research` endpoint remains available for non-streaming requests.

## Getting Started

### Prerequisites

Before running the project locally, make sure you have the following installed:

- Python 3.11 or later
- Node.js and npm
- An OpenAI API key
- A Tavily API key

### Clone the Repository

```bash
git clone https://github.com/andref218/ai_research_intelligence.git

cd ai_research_intelligence
````

### Backend Setup

Navigate to the project root directory.

Create and activate a Python virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the project dependencies:

```bash
pip install -e .
```

Create a `.env` file in the project root and configure the required environment variables:

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Start the FastAPI development server:

```bash
uvicorn app.api.main:app --reload
```

The backend API documentation will be available at:

http://localhost:8000/docs

### Frontend Setup

Open a second terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install the dependencies:

```bash
npm install
```

Create a `.env.local` file in the frontend directory:

```env
VITE_API_URL=http://localhost:8000
```

Start the Vite development server:

```bash
npm run dev
```

Open the local URL displayed by Vite.

## Generated Reports

The platform supports the generation of research reports in multiple formats:

| Format                | Description                                       |
| --------------------- | ------------------------------------------------- |
| **Markdown**          | Structured research report in Markdown format.    |
| **PDF**               | Portable document version of the research report. |
| **PowerPoint (PPTX)** | Presentation containing the research findings.    |

Generated reports are stored temporarily and made available for download through the application.

## Future Improvements

Potential future enhancements include:

- **Iterative Verification and Feedback:** Implement a feedback loop between the Verification & Analysis agent and the research agents to improve unsupported or incomplete findings.
- **Advanced Observability:** Introduce more detailed execution tracing and monitoring across the multi-agent workflow.
- **Token Usage and Cost Monitoring:** Track token consumption and execution costs at agent level.
- **Research Evaluation:** Implement automated evaluation mechanisms to assess research quality, source reliability, and factual accuracy.
- **Additional Research Sources:** Expand the platform with further external research integrations.

---

## Target Audience

This project is designed for businesses, researchers, and decision-makers looking to automate and improve their market and technology research processes using AI.

It is particularly relevant for organizations that want to:

- Automate research workflows and reduce the manual effort required to gather and analyze information.
- Generate structured market, technology, and competitor research through specialized AI agents.
- Analyze multiple research areas concurrently to accelerate the research process.
- Improve the reliability of research findings through a dedicated verification and analysis stage.
- Transform research findings into structured reports with executive summaries, key findings, and strategic recommendations.
- Generate downloadable research reports in Markdown, PDF, and PowerPoint formats.

---

## Repository

GitHub:

https://github.com/andref218/ai_research_intelligence

---

## Author

**André Fonseca**

- GitHub: https://github.com/andref218

---

## Final Note

AI Research Intelligence Platform is a practical exploration of combining **specialized AI agents, Model Context Protocol (MCP) integrations, parallel execution, and deterministic orchestration** in a unified research workflow system.

The current implementation demonstrates the complete research lifecycle—from research planning and parallel market, technology, and competitor analysis to findings verification and structured report generation. It also integrates real-time progress updates through Server-Sent Events (SSE) and supports exporting research results to Markdown, PDF, and PowerPoint formats.

Further work will focus on improving research quality, strengthening verification mechanisms, optimizing agent execution, and enhancing the overall reliability and user experience of the platform.
