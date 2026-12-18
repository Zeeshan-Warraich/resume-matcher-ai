
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "evaluation" / "golden_pairs.jsonl"

REQUIRED_FIELDS = {
    "pair_id",
    "candidate_id",
    "job_id",
    "role_family",
    "experience_band",
    "resume_length",
    "resume_text",
    "required_skills",
    "preferred_skills",
    "relevance_label",
}

VALID_ROLES = {"backend", "ai_ml", "frontend", "data"}
VALID_EXPERIENCE = {"fresh_graduate", "experienced"}
VALID_LENGTHS = {"short", "long"}
VALID_LABELS = {0, 1, 2, 3}


def validate_dataset():
    errors = []

    if not DATA_FILE.exists():
        print("ERROR: Dataset file not found.")
        return

    records = []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                errors.append(f"Line {line_number}: Invalid JSON.")

    pair_ids = []
    role_counts = Counter()
    label_counts = Counter()
    experience_counts = Counter()
    length_counts = Counter()
    resume_texts = Counter()

    for index, record in enumerate(records, start=1):
        missing = REQUIRED_FIELDS - record.keys()

        if missing:
            errors.append(
                f"Record {index}: Missing fields {sorted(missing)}"
            )
            continue

        pair_ids.append(record["pair_id"])

        if record["role_family"] not in VALID_ROLES:
            errors.append(f"Record {index}: Invalid role family.")

        if record["experience_band"] not in VALID_EXPERIENCE:
            errors.append(f"Record {index}: Invalid experience band.")

        if record["resume_length"] not in VALID_LENGTHS:
            errors.append(f"Record {index}: Invalid resume length.")

        if (
            not isinstance(record["relevance_label"], int)
            or isinstance(record["relevance_label"], bool)
            or record["relevance_label"] not in VALID_LABELS
        ):
            errors.append(f"Record {index}: Invalid relevance label.")

        if not isinstance(record["resume_text"], str) or not record["resume_text"].strip():
            errors.append(f"Record {index}: Empty or invalid resume text.")

        for field in ("required_skills", "preferred_skills"):
            if not isinstance(record[field], list):
                errors.append(f"Record {index}: {field} must be a list.")

        role_counts[record["role_family"]] += 1
        label_counts[record["relevance_label"]] += 1
        experience_counts[record["experience_band"]] += 1
        length_counts[record["resume_length"]] += 1
        resume_texts[record["resume_text"]] += 1

    if len(pair_ids) != len(set(pair_ids)):
        errors.append("Duplicate pair IDs found.")

    if len(records) != 120:
        errors.append(f"Expected 120 records, found {len(records)}.")

    if set(role_counts) != VALID_ROLES:
        errors.append("Dataset must contain all four role families.")

    if any(count != 30 for count in role_counts.values()):
        errors.append("Each role family must contain exactly 30 records.")

    hard_negatives = label_counts[0]

    if hard_negatives < 24:
        errors.append("Hard negatives must make up at least 20%.")

    print("\n--- Golden Dataset Validation ---")
    print("Total records:", len(records))
    print("Role distribution:", dict(role_counts))
    print("Label distribution:", dict(label_counts))
    print("Experience distribution:", dict(experience_counts))
    print("Resume length distribution:", dict(length_counts))
    print("Unique resume texts:", len(resume_texts))

    if errors:
        print("\nValidation FAILED:")
        for error in errors:
            print("-", error)
    else:
        print("\nValidation PASSED!")
        print("All structural checks passed.")


if __name__ == "__main__":
    validate_dataset()
