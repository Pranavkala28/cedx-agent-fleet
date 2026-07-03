import json
import sys
from pathlib import Path

AUDIT_PATH = Path("out/audit.json")


def replay_record(record_id: str):
    if not AUDIT_PATH.exists():
        print("No audit log found. Run the pipeline first.")
        return

    with open(AUDIT_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)

    events = audit.get("events", [])
    records = audit.get("records", [])

    record_events = [e for e in events if e.get("record_id") == record_id]
    record_summary = next((r for r in records if r.get("id") == record_id), None)

    if not record_events and not record_summary:
        print(f"No replay data found for {record_id}")
        return

    print(f"Replay for {record_id}")
    print("-" * 60)

    if record_summary:
        print("Record Summary")
        print(json.dumps(record_summary, indent=2))
        print("-" * 60)

    print("Event Timeline")
    for event in record_events:
        print(f"[{event.get('ts')}]")
        print(f"Actor : {event.get('actor')}")
        print(f"Action: {event.get('action')}")
        print(f"Status: {event.get('status')}")
        print(f"Details: {json.dumps(event.get('details', {}), indent=2)}")
        print("-" * 60)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m app.replay REC-001")
    else:
        replay_record(sys.argv[1])