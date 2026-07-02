import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CASE_ID = "CEDX-24607F"
AUDIT_PATH = Path("out/audit.json")


def write_audit_event(
    record_id: str,
    agent: str,
    action: str,
    status: str,
    details: dict[str, Any] | None = None,
):
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)

    event = {
        "case_id": CASE_ID,
        "record_id": record_id,
        "agent": agent,
        "action": action,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "details": details or {},
    }

    existing_events = []

    if AUDIT_PATH.exists():
        with open(AUDIT_PATH, "r", encoding="utf-8") as f:
            existing_events = json.load(f)

    existing_events.append(event)

    with open(AUDIT_PATH, "w", encoding="utf-8") as f:
        json.dump(existing_events, f, indent=2)

    return event