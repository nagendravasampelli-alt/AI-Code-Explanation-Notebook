"""Validated local JSON/CSV persistence."""
from __future__ import annotations
import csv, json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
JSON_FILE = DATA_DIR / "records.json"
CSV_FILE = DATA_DIR / "records.csv"
FIELDS = ["id", "title", "category", "language", "status", "priority",
          "created_at", "updated_at", "deadline", "original_code",
          "suggestion", "test_result", "notes"]

def ensure_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not JSON_FILE.exists():
        JSON_FILE.write_text("[]", encoding="utf-8")
    if not CSV_FILE.exists():
        with CSV_FILE.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()

def load_records():
    ensure_data()
    try:
        raw = json.loads(JSON_FILE.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            raise ValueError("JSON root must be a list")
        return [validate_record(r) for r in raw if isinstance(r, dict)]
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        backup = JSON_FILE.with_suffix(".corrupt.json")
        try:
            JSON_FILE.replace(backup)
        except OSError:
            pass
        JSON_FILE.write_text("[]", encoding="utf-8")
        print(f"[Storage warning] Could not read records; started fresh. Details: {exc}")
        return []

def save_records(records):
    ensure_data()
    clean = [validate_record(r) for r in records]
    temp = JSON_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(clean, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(JSON_FILE)
    with CSV_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(clean)

def validate_record(record):
    if not isinstance(record, dict):
        raise ValueError("Each record must be an object")
    missing = [k for k in FIELDS if k not in record]
    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}")
    result = {k: str(record.get(k, "")) for k in FIELDS}
    if not result["id"] or not result["title"]:
        raise ValueError("Record ID and title are required")
    if result["status"] not in {"Draft", "Suggested", "Testing", "Passed", "Needs work", "Archived"}:
        raise ValueError("Invalid status")
    if result["priority"] not in {"Low", "Medium", "High", "Critical"}:
        raise ValueError("Invalid priority")
    return result

def import_csv(path):
    imported, errors = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV file has no header row")
        for line, row in enumerate(reader, start=2):
            try:
                rec = validate_record(row)
                imported.append(rec)
            except Exception as exc:
                errors.append(f"Row {line}: {exc}")
    return imported, errors
