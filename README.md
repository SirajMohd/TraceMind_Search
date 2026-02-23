# TraceMind Search: End-to-End Incident Analysis Flow

To successfully demonstrate the automated root-cause analysis flow, both the **Front-End Incident Creator** and the **TraceMind Middleware** must be running in coordination. This guide outlines how to orchestrate these components to bridge the gap between user incidents and technical observability.

---

## System Architecture

The flow relies on the integration of a simulated banking environment and an intelligent automation layer.

### 1. The Middleware App (The "Brain")

The middleware acts as the central orchestrator. It listens for Jira events, queries the Elastic Data Stream, performs AI reasoning locally via Ollama, and closes the loop in Jira.

* **Setup:** Ensure your `.env` file contains valid Elastic and Jira credentials.
* **AI Warm-up:** Ensure Ollama is running (`ollama run llama3.2`).
* **Execution:** ```bash
uvicorn main:app --reload --port 8000
```

```


* **Tunneling:** Use **ngrok** to expose the port so Jira Cloud can reach your local instance: `ngrok http 8000`.

### 2. The Front-End Incident Creator (The "Trigger")

This application (or mock generator script) simulates the real-world banking failures that an analyst would encounter.

* **Execution:** Run the incident creator to push technical traces for a specific client (e.g., `CUST-1002`) into **Elasticsearch**.
* **Verification:** Confirm the logs are indexed and searchable in the Kibana Discover tab before proceeding.

---

## Working the Flow: Step-by-Step

1. **Initialize Services:** Start the Middleware and ensure the **ngrok** URL is updated in your **Jira Webhook settings**.
2. **Generate the Trace:** Use the **Front-End Incident Creator** to simulate a transaction failure. This ensures there is a technical "crime scene" waiting in Elasticsearch.
3. **Log the Ticket:** Create a new Jira issue. Ensure the description or custom field contains the Client ID used in the previous step (e.g., `CUST-1002`).
4. **Automated Discovery:** * Jira triggers the middleware via the ngrok webhook.
* The middleware automatically correlates the Jira ID to the technical trace in **Elasticsearch**.
* **Llama 3.2** analyzes the logs to determine the root cause.


5. **Review the Outcome:** Refresh the Jira ticket to view the **AI Incident Analysis** comment and download the attached technical JSON file.

---

## Combined Tech Stack

* **Observability:** Elasticsearch, Kibana, Elastic Agent.
* **AI Engine:** Ollama (Llama 3.2).
* **Networking:** ngrok (Jira Cloud to Local Tunnel).
* **Logic:** FastAPI, Python 3.10+.
* **Persistence:** SQLite (Idempotency Tracking).

---

**Note:** Always ensure the **Front-End Incident Creator** has finished indexing logs before creating the Jira ticket, as the middleware performs an immediate "Discovery" search upon receiving the webhook.
