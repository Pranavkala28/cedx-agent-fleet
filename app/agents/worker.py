"""
Worker agent.

Produces structured summaries and recommendations
for records accepted by the Orchestrator.
"""
from app.models.schemas import Record, WorkerOutput


def draft_output(record: Record) -> WorkerOutput:
    summary = (
        f"Request submitted by {record.owner} "
        f"under category '{record.category}' for an amount of "
        f"{record.amount:.2f}, with a required completion date of "
        f"{record.deadline}."
    )

    recommendation = (
        "The request passed all orchestration and validation checks. "
        "It is recommended to proceed with the standard approval workflow."
    )

    return WorkerOutput(
        record_id=record.id,
        summary=summary,
        recommendation=recommendation,
        confidence=0.92,
        status="DRAFTED",
    )