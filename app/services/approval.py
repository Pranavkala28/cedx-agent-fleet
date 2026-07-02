from app.models.schemas import Record, VerifierOutput


CASE_ID = "CEDX-24607F"
SECOND_APPROVER_ROLE = "finance_controller"
SECOND_APPROVER_THRESHOLD = 53000


def required_approvers(record: Record) -> list[str]:
    approvers = ["ops_manager"]

    if record.amount is not None and record.amount >= SECOND_APPROVER_THRESHOLD:
        approvers.append(SECOND_APPROVER_ROLE)

    return approvers


def is_delivery_approved(record: Record, verification: VerifierOutput) -> dict:
    approvers = required_approvers(record)

    return {
        "case_id": CASE_ID,
        "record_id": record.id,
        "approved": verification.approved,
        "required_approvers": approvers,
        "approval_status": "APPROVED" if verification.approved else "REJECTED",
    }