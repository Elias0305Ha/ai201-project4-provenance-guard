import json
import os
from datetime import datetime, timezone

LOG_FILE = "audit_log.jsonl"


def write_entry(entry):
    """Append one structured entry (a dict) to the audit log as a JSON line."""
    entry["timestamp"] = datetime.now(timezone.utc).isoformat()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def read_entries(limit=50):
    """Return the most recent log entries as a list of dicts."""
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    entries = [json.loads(line) for line in lines]
    return entries[-limit:][::-1]  # most recent first