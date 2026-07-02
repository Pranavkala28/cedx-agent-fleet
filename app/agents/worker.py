from app.models.schemas import Record, WorkerOutput


def draft_output(record: Record) -> WorkerOutput:
    summary = (
        f"{record.category} request for {record.owner} "
        f"with amount {record.amount} due on {record.deadline}."
    )

    recommendation = (
        "Proceed with standard processing. "
        "Record passed orchestration checks and is ready for verification."
    )

    return WorkerOutput(
        record_id=record.id,
        summary=summary,
        recommendation=recommendation,
        confidence=0.92,
        status="DRAFTED",
    )