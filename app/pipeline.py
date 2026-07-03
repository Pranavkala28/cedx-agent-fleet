"""
Main orchestration pipeline.

Flow:
Intake
→ Orchestrator
→ Worker
→ Verifier
→ Approval
→ Delivery
→ Audit
"""
import json
from pathlib import Path

from app.services.intake import load_feed
from app.agents.orchestrator import validate_record
from app.agents.worker import draft_output
from app.agents.verifier import verify_output
from app.models.schemas import Decision
from app.services.approval import is_delivery_approved
from app.services.audit import (
    write_audit_event,
    add_audit_record,
    reset_audit_bundle,
    now_iso,
    sha256_obj,
)
from app.services.delivery import deliver_record


class AgentPipeline:
    def __init__(self):
        self.records = []
        self.accepted = []
        self.blocked = []
        self.drafts = []
        self.verified = []
        self.approvals = []
        self.delivered = []

    def run(self):
        reset_audit_bundle()
        self.records = load_feed()

        for record in self.records:
            validation = validate_record(record)

            write_audit_event(
                record_id=record.id,
                agent="orchestrator",
                action="validate_record",
                status=validation.decision.value,
                details={
                    "reason_code": validation.reason_code.value,
                    "message": validation.message,
                },
            )

            if validation.decision == Decision.BLOCKED:
                self.blocked.append(validation)

                add_audit_record(
                    {
                        "id": record.id,
                        "version": record.version,
                        "source_format": "feed",
                        "status": "exception",
                        "reason_code": validation.reason_code.value,
                        "reason_class": "A",
                        "transcript_hash": None,
                        "delivered_fields": None,
                        "delivered_fields_hash": None,
                        "agent_trace": [
                            {
                                "agent": "orchestrator",
                                "model": None,
                                "prompt_version": "rules-v1",
                                "tokens_in": None,
                                "tokens_out": None,
                                "cost_usd": 0.0,
                                "latency_ms": 0,
                                "retries": 0,
                                "transcript_hash": None,
                                "status": "rejected",
                                "verdict": None,
                            }
                        ],
                        "approval_trail": [
                            {
                                "state": "blocked",
                                "actor": "orchestrator",
                                "ts": now_iso(),
                                "reason": validation.message,
                            }
                        ],
                    }
                )
                continue

            self.accepted.append(record)

            draft = draft_output(record)
            self.drafts.append(draft)

            write_audit_event(
                record_id=record.id,
                agent="worker",
                action="draft_output",
                status=draft.status,
                details={
                    "confidence": draft.confidence,
                    "summary": draft.summary,
                },
            )

            verification = verify_output(record, draft)
            self.verified.append(verification)

            write_audit_event(
                record_id=record.id,
                agent="verifier",
                action="verify_output",
                status="APPROVED" if verification.approved else "REJECTED",
                details={
                    "reason": verification.reason,
                    "checked_fields": verification.checked_fields,
                },
            )

            approval = is_delivery_approved(record, verification)
            self.approvals.append(approval)

            delivered_fields = {
                "record_id": record.id,
                "owner": record.owner,
                "category": record.category,
                "amount": record.amount,
                "deadline": record.deadline,
                "summary": draft.summary,
                "recommendation": draft.recommendation,
            }

            delivered_fields_hash = sha256_obj(delivered_fields)

            transcript_response = {
                "record_id": record.id,
                "delivered_fields": delivered_fields,
            }

            response_hash = sha256_obj(transcript_response)
            transcript_hash = response_hash

            transcript = {
                "case_id": "CEDX-24607F",
                "record_id": record.id,
                "agent": "worker",
                "prompt_version": "worker-v1",
                "response": transcript_response,
                "response_hash": response_hash,
                "delivered_fields_hash": delivered_fields_hash,
            }

            transcript_filename = response_hash.split(":")[-1] + ".json"
            transcript_path = Path("transcripts") / transcript_filename
            transcript_path.parent.mkdir(parents=True, exist_ok=True)

            with open(transcript_path, "w", encoding="utf-8") as f:
                json.dump(transcript, f, indent=2)

            add_audit_record(
                {
                    "id": record.id,
                    "version": record.version,
                    "source_format": "feed",
                    "status": "delivered" if approval["approved"] else "exception",
                    "reason_code": None if approval["approved"] else validation.reason_code.value,
                    "reason_class": None if approval["approved"] else "A",
                    "transcript_hash": transcript_hash if approval["approved"] else None,
                    "delivered_fields": delivered_fields if approval["approved"] else None,
                    "delivered_fields_hash": delivered_fields_hash if approval["approved"] else None,
                    "agent_trace": [
                        {
                            "agent": "worker",
                            "model": "fallback",
                            "prompt_version": "worker-v1",
                            "tokens_in": 0,
                            "tokens_out": 0,
                            "cost_usd": 0.0,
                            "latency_ms": 0,
                            "retries": 0,
                            "transcript_hash": transcript_hash,
                            "status": "ok",
                            "verdict": None,
                        },
                        {
                            "agent": "verifier",
                            "model": None,
                            "prompt_version": "verifier-v1",
                            "tokens_in": None,
                            "tokens_out": None,
                            "cost_usd": 0.0,
                            "latency_ms": 0,
                            "retries": 0,
                            "transcript_hash": None,
                            "status": "ok",
                            "verdict": "pass" if verification.approved else "fail",
                        },
                    ],
                    "approval_trail": [
                        {
                            "state": "approved" if approval["approved"] else "blocked",
                            "actor": "approval_engine",
                            "ts": now_iso(),
                            "reason": None if approval["approved"] else verification.reason,
                        }
                    ],
                }
            )

            write_audit_event(
                record_id=record.id,
                agent="approval_engine",
                action="evaluate_approval",
                status=approval["approval_status"],
                details={
                    "required_approvers": approval["required_approvers"],
                    "case_id": approval["case_id"],
                },
            )

            if approval["approved"]:
                output_path = deliver_record(record, draft, verification, approval)
                self.delivered.append(str(output_path))

                write_audit_event(
                    record_id=record.id,
                    agent="delivery",
                    action="deliver_record",
                    status="DELIVERED",
                    details={
                        "output_path": str(output_path),
                    },
                )

        return self

    def print_summary(self):
        print(f"Loaded: {len(self.records)}")
        print(f"Accepted: {len(self.accepted)}")
        print(f"Blocked: {len(self.blocked)}")
        print(f"Drafted: {len(self.drafts)}")
        print(f"Verified: {len([v for v in self.verified if v.approved])}")
        print(f"Approved for delivery: {len([a for a in self.approvals if a['approved']])}")
        print(f"Delivered: {len(self.delivered)}")

        print("\nBlocked records:")
        for item in self.blocked:
            print(f"{item.record_id} | {item.reason_code.value} | {item.message}")

        print("\nWorker + Verifier:")
        for item in self.verified:
            print(f"{item.record_id} | Verified: {item.approved} | {item.reason}")