import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CASE_ID = "CEDX-24607F"
AUDIT_PATH = Path("out/audit.json")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_obj(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def base_audit_bundle() -> dict:
    return {
        "case_id": CASE_ID,
        "pipeline_version": "1.0.0",
        "generated_at": now_iso(),
        "seed_dir": "seed",
        "pipeline_now": "2026-07-01",
        "amendment": {
            "role": "finance_controller",
            "threshold": 53000,
        },
        "agents": [
            {
                "name": "orchestrator",
                "role": "orchestrator",
                "models": [],
                "prompt_version": "rules-v1",
                "can_call": ["worker"],
            },
            {
                "name": "worker",
                "role": "worker",
                "models": ["gpt-4o-mini", "fallback"],
                "prompt_version": "worker-v1",
                "can_call": ["verifier"],
            },
            {
                "name": "verifier",
                "role": "verifier",
                "models": [],
                "prompt_version": "verifier-v1",
                "can_call": [],
            },
        ],
        "cost": {
            "total_usd": 0.0,
            "avg_usd_per_record": 0.0,
            "p95_latency_ms": 0,
            "records": 0,
            "projected_usd_per_10k": 0.0,
        },
        "output_package_hash": sha256_obj({}),
        "records": [],
        "events": [],
    }


def load_audit_bundle() -> dict:
    if not AUDIT_PATH.exists():
        return base_audit_bundle()

    with open(AUDIT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_audit_bundle(bundle: dict) -> None:
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(AUDIT_PATH, "w", encoding="utf-8") as f:
        json.dump(bundle, f, indent=2)


def reset_audit_bundle() -> None:
    save_audit_bundle(base_audit_bundle())


def write_audit_event(
    record_id: str | None,
    agent: str,
    action: str,
    status: str,
    details: dict[str, Any] | None = None,
) -> dict:
    bundle = load_audit_bundle()

    event = {
        "seq": len(bundle["events"]),
        "ts": now_iso(),
        "actor": agent,
        "action": action,
        "record_id": record_id,
        "status": status,
        "details": details or {},
    }

    bundle["events"].append(event)
    save_audit_bundle(bundle)

    return event


def add_audit_record(record_summary: dict) -> None:
    bundle = load_audit_bundle()
    bundle["records"].append(record_summary)

    total_cost = 0.0
    latencies = []

    for rec in bundle["records"]:
        for span in rec.get("agent_trace", []):
            total_cost += span.get("cost_usd") or 0.0
            if span.get("latency_ms") is not None:
                latencies.append(span["latency_ms"])

    bundle["cost"]["total_usd"] = round(total_cost, 6)
    bundle["cost"]["records"] = len(bundle["records"])
    bundle["cost"]["avg_usd_per_record"] = round(total_cost / max(len(bundle["records"]), 1), 6)
    bundle["cost"]["projected_usd_per_10k"] = round(bundle["cost"]["avg_usd_per_record"] * 10000, 4)
    bundle["cost"]["p95_latency_ms"] = sorted(latencies)[int(len(latencies) * 0.95) - 1] if latencies else 0

    delivered_fields = [
        rec.get("delivered_fields")
        for rec in bundle["records"]
        if rec.get("status") == "delivered"
    ]
    bundle["output_package_hash"] = sha256_obj(delivered_fields)

    save_audit_bundle(bundle)