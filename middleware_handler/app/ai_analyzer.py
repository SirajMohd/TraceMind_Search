import json
import logging
import requests

logger = logging.getLogger("ai-analyzer")

def summarize_journey(logs):
    """
    Uses a local Ollama model to explain technical traces in plain English.
    """
    if not logs:
        return "No technical logs found."

    # Prepare a condensed timeline for the model to process
    log_timeline = "\n".join([
        f"[{l.get('@timestamp', 'N/A')}] {l.get('service', 'N/A')}: {l.get('message', 'N/A')}"
        for l in logs
    ])

    prompt = f"""
    Explain this banking failure for a Financial Analyst:
    {log_timeline}
    
    1. One-sentence summary.
    2. Short sequence of events.
    3. Root cause (Business vs System).
    """

    payload = {
        "model": "llama3.2",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False
    }

    try:
        # 90s timeout to allow the model to load into memory
        response = requests.post(
            "http://localhost:11434/api/chat",
            json=payload,
            timeout=90 
        )
        response.raise_for_status()
        return response.json()['message']['content']
    except Exception as e:
        logger.error("Ollama failed: %s", str(e))
        return "⚠️ Local AI is warming up. Technical logs are attached below."