import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
OUTPUT_FILE = ROOT / "quizbowl_topics.json"

SOURCE_FILES = {
    "art": "art_list.json",
    "literature": "literature_list.json",
    "military": "military_list.json",
    "music": "music_list.json",
    "people": "people_list.json",
}

FIELD_ALIASES = {
    "title": ("title", "Title"),
    "type": ("type", "Type"),
    "creator": ("creator", "Creator"),
    "date": ("date", "Date"),
    "frequency": ("frequency", "Frequency", "Freq.", "Freq"),
    "significance": ("significance", "Significance"),
}


def first_value(row: dict[str, Any], aliases: tuple[str, ...]) -> Any:
    for key in aliases:
        value = row.get(key)
        if value not in (None, "", []):
            return value
    return None


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()
    return text or None


def clean_frequency(value: Any) -> int | None:
    text = clean_text(value)
    if text is None:
        return None
    match = re.search(r"\d+", text.replace(",", ""))
    return int(match.group()) if match else None


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "topic"


def normalize_record(category: str, source_file: str, index: int, row: dict[str, Any]) -> dict[str, Any] | None:
    title = clean_text(first_value(row, FIELD_ALIASES["title"]))
    if title is None:
        return None

    record = {
        "id": f"{category}-{index + 1:04d}-{slugify(title)[:60]}",
        "category": category,
        "title": title,
        "type": clean_text(first_value(row, FIELD_ALIASES["type"])),
        "creator": clean_text(first_value(row, FIELD_ALIASES["creator"])),
        "date": clean_text(first_value(row, FIELD_ALIASES["date"])),
        "frequency": clean_frequency(first_value(row, FIELD_ALIASES["frequency"])),
        "significance": clean_text(first_value(row, FIELD_ALIASES["significance"])),
        "source": {
            "file": source_file,
            "index": index,
        },
    }
    return record


def build_database() -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    skipped_by_category: Counter[str] = Counter()

    for category, filename in SOURCE_FILES.items():
        data = json.loads((ROOT / filename).read_text())
        for index, row in enumerate(data):
            if not isinstance(row, dict):
                skipped_by_category[category] += 1
                continue

            record = normalize_record(category, filename, index, row)
            if record is None:
                skipped_by_category[category] += 1
                continue
            records.append(record)

    title_seen: dict[tuple[str, str], int] = defaultdict(int)
    duplicate_titles: Counter[str] = Counter()
    for record in records:
        key = (record["category"], record["title"].casefold())
        title_seen[key] += 1
        if title_seen[key] > 1:
            duplicate_titles[record["category"]] += 1

    category_counts = Counter(record["category"] for record in records)
    missing_counts = {
        field: sum(1 for record in records if record[field] is None)
        for field in ("type", "creator", "date", "frequency", "significance")
    }

    return {
        "schema_version": 1,
        "description": "Normalized quizbowl topic records generated from the raw category JSON files.",
        "records": records,
        "stats": {
            "total_records": len(records),
            "category_counts": dict(sorted(category_counts.items())),
            "skipped_by_category": dict(sorted(skipped_by_category.items())),
            "duplicate_titles_by_category": dict(sorted(duplicate_titles.items())),
            "missing_counts": missing_counts,
        },
    }


def main() -> None:
    database = build_database()
    OUTPUT_FILE.write_text(json.dumps(database, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {database['stats']['total_records']} records to {OUTPUT_FILE.name}")
    print(json.dumps(database["stats"], indent=2))


if __name__ == "__main__":
    main()
