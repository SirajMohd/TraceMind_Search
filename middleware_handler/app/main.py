import json
import re
import logging
from fastapi import FastAPI, Request, Response
from app.db import init_db, upsert_mapping, mark_sent, mark_failed, mark_no_logs, mark_processing
from app.jira_client import attach_logs_to_jira, write_incident_to_jira, extract_issue_key
from app.elastic_client import discover_correlation_id, fetch_full_trace
from app.ai_analyzer import summarize_journey

app = FastAPI()
logger = logging.getLogger("jira-webhook")
logger.setLevel(logging.INFO)

@app.on_event("startup")
async def startup():
    init_db()

def extract_client_id_from_payload(payload: dict):
    try:
        fields = payload.get("issue", {}).get("fields", {})
        client_id = fields.get("customfield_10119")
        if client_id and isinstance(client_id, str) and client_id.strip():
            return client_id.strip()
        desc = fields.get("description") or ""
        m = re.search(r"(CUST-[0-9]+)", desc)
        return m.group(1) if m else None
    except Exception:
        return None

@app.post("/jira-webhook")
async def jira_webhook(request: Request):
    try:
        payload = await request.json()
    except Exception:
        return Response(content="invalid json", status_code=400)

    # Prevent loop recursion
    webhook_event = payload.get("webhookEvent")
    if webhook_event == "jira:issue_updated" and payload.get("issue_event_type_name") in ["issue_commented", "issue_generic"]:
        return {"status": "ignored"}

    issue_key = payload.get("issue", {}).get("key") or extract_issue_key(payload)
    client_id = extract_client_id_from_payload(payload)
    
    if not client_id:
        return {"status": "ignored", "reason": "No Client ID"}

    # 1. DISCOVERY
    correlation_id = discover_correlation_id(client_id)
    if not correlation_id:
        write_incident_to_jira(issue_key, f"err-{client_id}", "🔍 No technical logs found in Elastic for this client.")
        return {"status": "no_logs"}

    incident_id = f"inc-{correlation_id}"
    mapping = upsert_mapping(incident_id, issue_key)
    if mapping.get("status") in ("sent", "completed"):
        return {"status": "already_processed"}

    mark_processing(incident_id)

    try:
        # 2. RETRIEVAL
        logs = fetch_full_trace(correlation_id)
        if logs:
            # 3. AI REASONING
            ai_summary = summarize_journey(logs)
            
            # 4. ACTION
            comment = f"h2. 🤖 AI Incident Analysis\n{ai_summary}\n\n📎 Full technical trace (JSON) attached."
            write_incident_to_jira(issue_key, incident_id, comment)
            attach_logs_to_jira(issue_key, logs, filename=f"{correlation_id}_trace.json")
            
            mark_sent(incident_id, {"log_count": len(logs)})
            return {"status": "ok"}
        else:
            mark_no_logs(incident_id)
            return {"status": "no_logs"}
    except Exception:
        logger.exception("Failed processing for %s", incident_id)
        mark_failed(incident_id, "Internal error")
        return Response(content="error", status_code=500)