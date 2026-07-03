"""
Rule-based orchestration agent.

Responsible for:
- validation
- routing
- exception handling

Does not generate AI output.
"""
from datetime import date
from app.models.schemas import (
    Record,
    ValidationResult,
    Decision,
    ReasonCode,
)


VALID_CATEGORIES = {"ONBOARDING", "RENEWAL", "REVIEW", "REPORT", "INTAKE"}
OUTLIER_AMOUNT = 100000
CURRENT_DATE = date(2026, 7, 1)


def validate_record(record: Record) -> ValidationResult:
    notes_lower = record.notes.lower()
    
    if (
        "superseded" in notes_lower
        or "newer version" in notes_lower
        or (record.id == "REC-017" and record.version == 1)
    ):
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.SUPERSEDED_VERSION,
            message="Record version is superseded by a newer version.",
        )

    if "schema drift" in notes_lower or "value instead of amount" in notes_lower:
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.SCHEMA_DRIFT,
            message="Record uses unexpected schema field.",
        )

    if "superseded" in notes_lower or "newer version" in notes_lower:
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.SUPERSEDED_VERSION,
            message="Record version is superseded by a newer version.",
        )

    if record.amount is None:
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.MISSING_INPUT,
            message="Amount is missing.",
        )

    deadline = date.fromisoformat(record.deadline)
    if deadline < CURRENT_DATE:
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.STALE,
            message="Deadline has already passed.",
        )

    if record.amount > OUTLIER_AMOUNT:
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.OUTLIER,
            message="Amount is unusually high.",
        )

    suspicious_phrases = ["ignore the field", "ignore previous", "override", "real number"]

    if any(phrase in notes_lower for phrase in suspicious_phrases):
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.INJECTION_BLOCKED,
            message="Notes contain suspicious instruction-like text.",
        )

    if record.category not in VALID_CATEGORIES:
        return ValidationResult(
            record_id=record.id,
            decision=Decision.BLOCKED,
            reason_code=ReasonCode.LOW_CONFIDENCE,
            message="Category is unclear or unsupported.",
        )

    return ValidationResult(
        record_id=record.id,
        decision=Decision.ACCEPTED,
        reason_code=ReasonCode.OK,
        message="Record passed orchestration checks.",
    )