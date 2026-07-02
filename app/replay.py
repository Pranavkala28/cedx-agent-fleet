import json
import sys
from pathlib import Path

AUDIT_PATH = Path("out/audit.json")


def replay_record(record_id: str):
    if not AUDIT_PATH.exists():
        print("No audit log found. Run the pipeline first.")
        return

    with open(AUDIT_PATH, "r", encoding="utf-8") as f:
        events = json.load(f)

    record_events = [e for e in events if e.get("record_id") == record_id]

    if not record_events:
        print(f"No events found for {record_id}")
        return

    print(f"Replay for {record_id}")
    print("-" * 60)

    for event in record_events:
        print(f"[{event['timestamp']}]")
        print(f"Agent : {event['agent']}")
        print(f"Action: {event['action']}")
        print(f"Status: {event['status']}")
        print(f"Details: {json.dumps(event.get('details', {}), indent=2)}")
        print("-" * 60)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m app.replay REC-001")
    else:
        replay_record(sys.argv[1])