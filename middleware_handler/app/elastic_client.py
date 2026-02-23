import json
import os
import re
import logging
from elasticsearch import Elasticsearch
from dotenv import load_dotenv, find_dotenv
from pathlib import Path

# Load .env configuration
env_path = Path(__file__).resolve().parents[1] / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    load_dotenv(find_dotenv())

logger = logging.getLogger("elastic-client")

# Initialize Elasticsearch
ELASTIC_URL = os.getenv("ELASTIC_URL")
ELASTIC_API_KEY = os.getenv("ELASTIC_API_KEY")
ELASTIC_CLOUD_ID = os.getenv("ELASTIC_CLOUD_ID")

es_kwargs = {}
if ELASTIC_URL:
    es_kwargs["hosts"] = [ELASTIC_URL]
elif ELASTIC_CLOUD_ID:
    es_kwargs["cloud_id"] = ELASTIC_CLOUD_ID
else:
    raise ValueError("Either ELASTIC_URL or ELASTIC_CLOUD_ID must be set.")

if ELASTIC_API_KEY:
    es_kwargs["api_key"] = ELASTIC_API_KEY

es = Elasticsearch(**es_kwargs)

def discover_correlation_id(client_id: str) -> str:
    """
    Finds the most recent technical session (correlation_id) for a Client ID.
    """
    logger.info("Discovering correlation_id for Client: %s", client_id)
    
    query = {
        "query": {
            "query_string": {
                "query": f"*{client_id}*",
                "fields": ["message", "log", "client_id"]
            }
        },
        "sort": [{"@timestamp": "desc"}],
        "size": 1
    }
    
    try:
        response = es.search(index="logs-*", body=query)
        hits = response.get("hits", {}).get("hits", [])
        
        if not hits:
            logger.warning("No logs found for Client ID: %s", client_id)
            return None
            
        source = hits[0]["_source"]
        cid = source.get("correlation_id")
        
        # Regex fallback for raw string logs
        if not cid:
            raw_content = str(source.get("message", source.get("log", "")))
            m = re.search(r'"correlation_id":\s*"([^"]+)"', raw_content)
            if m:
                cid = m.group(1)
        
        return cid
    except Exception as e:
        logger.error("Discovery failed: %s", str(e))
        return None

def fetch_full_trace(correlation_id: str) -> list:
    """
    Reconstructs the full timeline for a specific technical correlation ID.
    """
    logger.info("Fetching full trace for Correlation ID: %s", correlation_id)
    
    body = {
        "query": {
            "query_string": {
                "query": f"*{correlation_id}*",
                "fields": ["message", "log", "correlation_id"]
            }
        },
        "sort": [{"@timestamp": "asc"}],
        "size": 50,
    }
    
    try:
        response = es.search(index="logs-*", body=body)
        trace = []
        for hit in response["hits"]["hits"]:
            source = hit["_source"]
            # Parse internal JSON if message is a string
            if "message" in source and isinstance(source["message"], str):
                json_match = re.search(r'\{.*"service".*\}', source["message"])
                if json_match:
                    try:
                        source.update(json.loads(json_match.group()))
                    except:
                        pass
            trace.append(source)
        return trace
    except Exception as e:
        logger.error("Trace fetch failed: %s", str(e))
        return []