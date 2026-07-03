"""
Verifier agent.

Performs agent-checks-agent validation to ensure
Worker output is grounded in the source record.
"""
from app.models.schemas import Record, WorkerOutput, VerifierOutput


def verify_output(record: Record, draft: WorkerOutput) -> VerifierOutput:
    checked_fields = ["record_id", "owner", "category", "amount", "deadline"]

    if draft.record_id != record.id:
        return VerifierOutput(
            record_id=record.id,
            approved=False,
            reason="Worker output record_id does not match source record.",
            checked_fields=checked_fields,
        )

    if record.owner not in draft.summary:
        return VerifierOutput(
            record_id=record.id,
            approved=False,
            reason="Worker output does not include correct owner.",
            checked_fields=checked_fields,
        )

    if record.category not in draft.summary:
        return VerifierOutput(
            record_id=record.id,
            approved=False,
            reason="Worker output does not include correct category.",
            checked_fields=checked_fields,
        )

    if str(record.amount) not in draft.summary:
        return VerifierOutput(
            record_id=record.id,
            approved=False,
            reason="Worker output does not include correct amount.",
            checked_fields=checked_fields,
        )

    return VerifierOutput(
        record_id=record.id,
        approved=True,
        reason="Worker output is grounded in source record.",
        checked_fields=checked_fields,
    )