import json
from pathlib import Path
from app.models.schemas import Record, WorkerOutput, VerifierOutput

DELIVERY_DIR = Path("out/delivered")


def deliver_record(
    record: Record,
    draft: WorkerOutput,
    verification: VerifierOutput,
    approval: dict,
) -> Path:
    DELIVERY_DIR.mkdir(parents=True, exist_ok=True)

    package = {
        "case_id": "CEDX-24607F",
        "record_id": record.id,
        "owner": record.owner,
        "category": record.category,
        "amount": record.amount,
        "deadline": record.deadline,
        "summary": draft.summary,
        "recommendation": draft.recommendation,
        "verification": {
            "approved": verification.approved,
            "reason": verification.reason,
        },
        "approval": approval,
    }

    output_path = DELIVERY_DIR / f"{record.id}_package.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(package, f, indent=2)

    return output_path