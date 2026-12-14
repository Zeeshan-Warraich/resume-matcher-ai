"""Tests for the synthetic dataset generator."""

import json

from pathlib import Path

import sys

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from matcher.data_gen import generate_dataset


def test_dataset_record_counts():
    """Verify that the generator produces the required record counts."""

    datasets = generate_dataset(seed=42)

    assert len(datasets["candidates"]) == 300
    assert len(datasets["jobs"]) == 60
    assert len(datasets["applications"]) == 1200


def test_same_seed_produces_identical_data(tmp_path):
    """Verify that two runs with the same seed produce identical files."""

    output_one = tmp_path / "run_one"
    output_two = tmp_path / "run_two"

    generate_dataset(seed=42, output_dir=output_one)
    generate_dataset(seed=42, output_dir=output_two)

    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "applications.jsonl",
    ]

    for filename in filenames:
        file_one = (output_one / filename).read_bytes()
        file_two = (output_two / filename).read_bytes()

        assert file_one == file_two


def test_candidate_structure():
    """Verify that candidate records contain the required fields."""

    datasets = generate_dataset(seed=42)

    candidate = datasets["candidates"][0]

    required_fields = {
        "candidate_id",
        "city",
        "years_exp",
        "raw_skills",
        "resume_text",
    }

    assert required_fields.issubset(candidate.keys())


def test_job_structure():
    """Verify that job records contain the required fields."""

    datasets = generate_dataset(seed=42)

    job = datasets["jobs"][0]

    required_fields = {
        "job_id",
        "title",
        "required_skills",
        "preferred_skills",
        "created_at",
    }

    assert required_fields.issubset(job.keys())


def test_application_structure_and_outcomes():
    """Verify application fields and binary shortlist outcomes."""

    datasets = generate_dataset(seed=42)

    for application in datasets["applications"]:
        assert "candidate_id" in application
        assert "job_id" in application
        assert "applied_at" in application
        assert application["shortlisted"] in (0, 1)


def test_generated_jsonl_is_valid(tmp_path):
    """Verify that generated JSONL files contain valid JSON records."""

    generate_dataset(seed=42, output_dir=tmp_path)

    for filename in [
        "candidates.jsonl",
        "jobs.jsonl",
        "applications.jsonl",
    ]:
        filepath = tmp_path / filename

        assert filepath.exists()

        with filepath.open("r", encoding="utf-8") as file:
            records = [json.loads(line) for line in file if line.strip()]

        assert len(records) > 0