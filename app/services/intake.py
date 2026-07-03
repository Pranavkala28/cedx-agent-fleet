import json
from pathlib import Path
from email import policy
from email.parser import BytesParser

from app.models.schemas import Record


def _parse_amount(raw: dict) -> float | None:
    if "amount" in raw and raw["amount"] is not None:
        return float(raw["amount"])

    if "value" in raw and raw["value"] is not None:
        # Normalize schema drift: partner feed used Value instead of Amount.
        return float(raw["value"])

    return None


def _parse_eml(path: Path) -> Record:
    msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
    body = msg.get_body(preferencelist=("plain",))

    text = body.get_content() if body else msg.get_content()
    fields = {}

    for line in text.splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        fields[key.strip().lower()] = value.strip()

    notes = fields.get("notes", "")

    if "value" in fields and "amount" not in fields:
        notes = f"{notes} Schema drift detected: source used Value instead of Amount."

    return Record(
        id=fields["id"],
        owner=fields["owner"],
        deadline=fields["deadline"],
        category=fields["category"],
        notes=notes,
        version=int(fields.get("version", 1)),
        amount=_parse_amount(fields),
    )


def load_feed(path: str = "seed/feed.json") -> list[Record]:
    feed_path = Path(path)

    if not feed_path.exists():
        raise FileNotFoundError(f"Could not find {feed_path}")

    with open(feed_path, "r", encoding="utf-8") as f:
        raw_records = json.load(f)

    records = [Record(**item) for item in raw_records]

    inbox_dir = feed_path.parent / "inbox"

    if inbox_dir.exists():
        for eml_path in sorted(inbox_dir.glob("*.eml")):
            records.append(_parse_eml(eml_path))

    return records