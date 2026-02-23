# TraceMind Search: Cognitive Observability Agent

**TraceMind Search** is an AI-powered observability agent that automates the link between business-level incidents and technical root causes. It reduces the investigation time for transaction failures from days to seconds by correlating Jira tickets with distributed Elastic traces and providing natural language analysis.

---

## Overview

When an incident is logged in Jira, TraceMind Search:

1. **Discovers:** Maps the Client ID to a technical Correlation ID via Elasticsearch.
2. **Retrieves:** Reconstructs the multi-service technical journey from Elastic Data Streams.
3. **Reasons:** Uses a local **Llama 3.2** model (via Ollama) to summarize the technical logs.
4. **Resolves:** Posts a plain-English root cause analysis to Jira and attaches the raw JSON evidence.

---

## Tech Stack

* **Languages:** Python 3.10+
* **Frameworks:** FastAPI, Uvicorn
* **Observability:** Elasticsearch, Kibana, Elastic Agent
* **AI Engine:** Ollama (Llama 3.2)
* **Networking:** ngrok (for Jira Cloud Webhooks)
* **Persistence:** SQLite (State Tracking)

---

## Installation & Setup

### 1. Prerequisites

* Ollama installed and running (`ollama serve`)
* Elasticsearch instance (Local or Cloud)
* Jira Cloud instance with API Token

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
ELASTIC_URL=your_elastic_endpoint
ELASTIC_API_KEY=your_api_key
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your_email
JIRA_API_TOKEN=your_token

```

### 3. Install Dependencies

```bash
pip install -r requirements.txt

```

### 4. Start the Agent

```bash
# Ensure Llama 3.2 is available
ollama run llama3.2

# Run the middleware
uvicorn main:app --reload --port 8000

# Start ngrok tunnel
ngrok http 8000

```

*Note: Update your Jira Webhook URL with the generated ngrok address.*

---

## Architecture

1. **Ingestion:** Elastic Agents collect logs from Dockerized microservices.
2. **Trigger:** Jira Webhook sends an issue payload to the FastAPI middleware.
3. **Correlation:** The `elastic_client` performs a `query_string` search to find the `correlation_id`.
4. **Analysis:** The `ai_analyzer` sends the technical trace to the local Ollama instance.
5. **Reporting:** The `jira_client` updates the ticket with a formatted AI summary and a JSON log attachment.

---

## Key Features

* **Privacy-First:** All log analysis happens locally via Ollama; sensitive banking data never leaves the local environment.
* **Zero-Manual-Touch:** Automates the "hop" between support and engineering teams.
* **Dual Reporting:** Provides a business-friendly summary for analysts and raw JSON for developers.

---

## Future Roadmap

* **Proactive Mitigation:** Using Elastic Machine Learning to detect and investigate anomalies before a user logs a ticket.
* **Multi-Agent Collaboration:** Integrating specialized agents for database and security-specific log analysis.