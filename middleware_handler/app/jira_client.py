import logging
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
AUTH = (JIRA_EMAIL, JIRA_API_TOKEN) if JIRA_EMAIL and JIRA_API_TOKEN else None

logger = logging.getLogger("jira-client")

def write_incident_to_jira(issue_key, incident_id, comment_text):
    """Posts a text comment (AI Summary) to the Jira issue."""
    if not JIRA_BASE_URL:
        raise ValueError("JIRA_BASE_URL is missing!")

    url = f"{JIRA_BASE_URL}/rest/api/2/issue/{issue_key}/comment"
    payload = {"body": f"Incident ID: {incident_id}\n\n{comment_text}"}
    headers = {"Content-Type": "application/json"}
    
    resp = requests.post(url, auth=AUTH, headers=headers, json=payload, timeout=15)
    resp.raise_for_status()
    return resp.json()

def attach_logs_to_jira(issue_key, logs, filename="trace_logs.json"):
    """Serializes logs to a JSON file and attaches it to the Jira issue."""
    url = f"{JIRA_BASE_URL}/rest/api/3/issue/{issue_key}/attachments"
    headers = {"X-Atlassian-Token": "no-check"}
    
    # Create temporary file locally
    temp_path = f"temp_{filename}"
    with open(temp_path, "w") as f:
        json.dump(logs, f, indent=2)
    
    try:
        with open(temp_path, "rb") as f:
            files = {"file": (filename, f, "application/json")}
            res = requests.post(url, files=files, auth=AUTH, headers=headers, timeout=60)
            res.raise_for_status()
            logger.info("Successfully attached logs to %s", issue_key)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def extract_issue_key(payload: dict) -> str:
    try:
        return payload.get("issue", {}).get("key")
    except Exception:
        return None