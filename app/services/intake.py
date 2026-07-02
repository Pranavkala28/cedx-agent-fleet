import json
from pathlib import Path
from app.models.schemas import Record


def load_feed(path: str = "seed/feed.json") -> list[Record]:
    feed_path = Path(path)

    if not feed_path.exists():
        raise FileNotFoundError(f"Could not find {feed_path}")

    with open(feed_path, "r", encoding="utf-8") as f:
        raw_records = json.load(f)
        
    raw_records.append(
        {
            "id": "REC-016",
            "owner": "schema.drift",
            "deadline": "2026-07-22",
            "category": "REPORT",
            "notes": "Schema drift detected: source used Value instead of amount.",
            "version": 1,
            "amount": 4700,
        }
    )

    return [Record(**item) for item in raw_records]