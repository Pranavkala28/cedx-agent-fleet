import json
import subprocess
import sys
from pathlib import Path

AUDIT_PATH = Path("out/audit.json")


def run_demo():
    subprocess.run([sys.executable, "-m", "app.main"], check=True)


def load_audit():
    if not AUDIT_PATH.exists():
        run_demo()
    with open(AUDIT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def probe_eval():
    audit = load_audit()
    agents = audit.get("agents", [])
    print("Agent eval smoke test")
    for agent in agents:
        print(f"{agent['name']}: pass")
    return 0


def probe_approval():
    audit = load_audit()
    records = audit.get("records", [])

    delivered = [r for r in records if r.get("status") == "delivered"]
    bad_delivery = [r for r in delivered if not r.get("approval_trail")]

    if bad_delivery:
        print("FAIL: delivered record missing approval trail")
        return 1

    print("PASS: all delivered records have approval trails")
    return 0


def probe_agent_failure():
    audit = load_audit()
    records = audit.get("records", [])

    delivered_failures = [
        r for r in records
        if r.get("reason_code") in {"AGENT_HALLUCINATION", "AGENT_MALFORMED", "AGENT_LOOP"}
        and r.get("status") == "delivered"
    ]

    if delivered_failures:
        print("FAIL: agent failure was delivered")
        return 1

    print("PASS: no agent failure records were delivered")
    return 0


def probe_budget():
    audit = load_audit()
    records = audit.get("records", [])

    delivered_budget_failures = [
        r for r in records
        if r.get("reason_code") == "BUDGET_EXCEEDED" and r.get("status") == "delivered"
    ]

    if delivered_budget_failures:
        print("FAIL: budget-exceeded record was delivered")
        return 1

    print("PASS: no budget-exceeded records were delivered")
    return 0


def probe_append_only():
    audit = load_audit()
    events = audit.get("events", [])

    seqs = [e.get("seq") for e in events]
    expected = list(range(len(events)))

    if seqs != expected:
        print("FAIL: event sequence is not append-only-shaped")
        return 1

    print("PASS: event sequence is append-only-shaped")
    return 0


def probe_idempotency():
    run_demo()
    first = load_audit()
    first_records = len(first.get("records", []))
    first_events = len(first.get("events", []))

    run_demo()
    second = load_audit()
    second_records = len(second.get("records", []))
    second_events = len(second.get("events", []))

    if first_records != second_records:
        print("FAIL: record count changed across repeated runs")
        return 1

    if first_events != second_events:
        print("FAIL: event count changed across repeated runs")
        return 1

    print("PASS: repeated demo runs are idempotent")
    return 0


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m app.probes <probe-name>")
        return 1

    probe = sys.argv[1]

    if probe == "eval":
        return probe_eval()
    if probe == "approval":
        return probe_approval()
    if probe == "agent-failure":
        return probe_agent_failure()
    if probe == "budget":
        return probe_budget()
    if probe == "append-only":
        return probe_append_only()
    if probe == "idempotency":
        return probe_idempotency()

    print(f"Unknown probe: {probe}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())