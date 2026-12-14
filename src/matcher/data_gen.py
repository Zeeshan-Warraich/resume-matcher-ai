
"""Deterministic synthetic dataset generator for Resume Matcher AI."""

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


# Project root: resume-matcher-ai/
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "synthetic"

# Fixed six-month window: January through June 2026.
START_DATE = datetime(2026, 1, 1, tzinfo=timezone.utc)
END_DATE = datetime(2026, 7, 1, tzinfo=timezone.utc)


CITIES = [
    "Islamabad", "Lahore", "Karachi", "Rawalpindi",
    "Faisalabad", "Peshawar", "Multan", "Remote",
]

FIRST_NAMES = [
    "Ali", "Ahmed", "Sara", "Ayesha", "Usman",
    "Fatima", "Hassan", "Zain", "Hira", "Bilal",
    "Mariam", "Hamza", "Noor", "Omar", "Sana",
]

LAST_NAMES = [
    "Khan", "Malik", "Ahmed", "Sheikh", "Raza",
    "Iqbal", "Shah", "Butt", "Qureshi", "Javed",
]

SKILLS = [
    "Python", "python ", "PYTHON",
    "JavaScript", "javascript", "TypeScript",
    "React", "Node.js", "NodeJS", "node js",
    "SQL", "PostgreSQL", "MySQL",
    "FastAPI", "Django", "Flask",
    "Machine Learning", "machine learning",
    "Scikit-learn", "TensorFlow", "PyTorch",
    "HTML", "CSS", "Git", "GitHub",
    "Docker", "AWS", "Azure",
    "Linux", "Networking", "REST APIs",
    "Pandas", "NumPy", "Data Analysis",
]

JOB_TEMPLATES = [
    ("Python Developer", ["Python", "SQL", "Git"]),
    ("Frontend Developer", ["JavaScript", "React", "CSS"]),
    ("Backend Developer", ["Python", "FastAPI", "SQL"]),
    ("Full Stack Developer", ["JavaScript", "React", "Node.js"]),
    ("Machine Learning Engineer", ["Python", "Machine Learning", "Scikit-learn"]),
    ("Data Analyst", ["Python", "SQL", "Data Analysis"]),
    ("DevOps Engineer", ["Linux", "Docker", "AWS"]),
    ("AI Engineer", ["Python", "PyTorch", "Machine Learning"]),
    ("Cloud Engineer", ["AWS", "Linux", "Docker"]),
    ("Software Engineer", ["Python", "Git", "SQL"]),
]

SKILL_ALIASES = {
    "python": "python",
    "javascript": "javascript",
    "node.js": "nodejs",
    "nodejs": "nodejs",
    "node js": "nodejs",
    "machine learning": "machine learning",
    "scikit-learn": "scikit-learn",
}


def random_timestamp(rng):
    """Generate a deterministic UTC timestamp within six months."""
    total_seconds = int((END_DATE - START_DATE).total_seconds())
    return START_DATE + timedelta(seconds=rng.randrange(total_seconds))


def timestamp_to_string(value):
    """Convert a datetime into a consistent ISO-8601 string."""
    return value.isoformat(timespec="seconds").replace("+00:00", "Z")


def normalize_skill(skill):
    """Basic internal normalization used for synthetic outcomes."""
    cleaned = skill.strip().lower()
    return SKILL_ALIASES.get(cleaned, cleaned)


def generate_candidates(rng, count=300):
    """Generate synthetic candidate profiles."""
    candidates = []

    for index in range(1, count + 1):
        is_fresh_graduate = rng.random() < 0.25

        years_exp = (
            0 if is_fresh_graduate
            else rng.randint(1, 12)
        )

        # Some profiles intentionally have very few skills.
        if is_fresh_graduate and rng.random() < 0.5:
            skill_count = rng.randint(1, 3)
        else:
            skill_count = rng.randint(3, 8)

        raw_skills = rng.sample(SKILLS, skill_count)

        first_name = rng.choice(FIRST_NAMES)
        last_name = rng.choice(LAST_NAMES)

        resume_text = (
            f"{first_name} {last_name} is a "
            f"{'fresh graduate' if is_fresh_graduate else 'professional'} "
            f"with {years_exp} years of experience. "
            f"Skills include: {', '.join(raw_skills)}."
        )

        candidates.append({
            "candidate_id": f"CAND-{index:04d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        })

    return candidates


def generate_jobs(rng, count=60):
    """Generate synthetic job postings."""
    jobs = []

    for index in range(1, count + 1):
        title, base_skills = rng.choice(JOB_TEMPLATES)

        required_skills = list(base_skills)

        # Occasionally introduce messy skill representations.
        if rng.random() < 0.5:
            required_skills = [
                rng.choice([
                    skill,
                    skill.lower(),
                    skill.upper(),
                    skill + " ",
                ])
                for skill in required_skills
            ]

        preferred_pool = [
            skill for skill in SKILLS
            if normalize_skill(skill)
            not in {normalize_skill(s) for s in required_skills}
        ]

        preferred_skills = rng.sample(
            preferred_pool,
            k=rng.randint(0, min(3, len(preferred_pool))),
        )

        jobs.append({
            "job_id": f"JOB-{index:03d}",
            "title": title,
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": timestamp_to_string(random_timestamp(rng)),
        })

    return jobs


def generate_applications(rng, candidates, jobs, count=1200):
    """Generate synthetic application outcomes."""
    applications = []

    # Sample unique candidate-job combinations.
    all_pairs = [
        (candidate, job)
        for candidate in candidates
        for job in jobs
    ]

    selected_pairs = rng.sample(all_pairs, count)

    for candidate, job in selected_pairs:
        candidate_skills = {
            normalize_skill(skill)
            for skill in candidate["raw_skills"]
        }

        required_skills = {
            normalize_skill(skill)
            for skill in job["required_skills"]
        }

        preferred_skills = {
            normalize_skill(skill)
            for skill in job["preferred_skills"]
        }

        required_matches = len(candidate_skills & required_skills)
        preferred_matches = len(candidate_skills & preferred_skills)

        # A simple synthetic outcome model, not a real hiring model.
        required_score = required_matches / max(len(required_skills), 1)
        preferred_score = preferred_matches / max(len(preferred_skills), 1)

        score = (
            required_score * 0.75
            + preferred_score * 0.15
            + min(candidate["years_exp"] / 10, 1) * 0.10
        )

        shortlist_probability = max(0.05, min(0.90, score))

        shortlisted = int(rng.random() < shortlist_probability)

        applications.append({
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": timestamp_to_string(random_timestamp(rng)),
            "shortlisted": shortlisted,
        })

    return applications


def write_jsonl(records, filepath):
    """Write records as deterministic JSON Lines."""
    with filepath.open("w", encoding="utf-8", newline="\n") as file:
        for record in records:
            line = json.dumps(
                record,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            file.write(line + "\n")


def generate_dataset(seed=42, output_dir=None):
    """
    Generate all datasets using a fixed seed.

    Returns the generated records and optionally writes JSONL files.
    """
    rng = random.Random(seed)

    candidates = generate_candidates(rng, count=300)
    jobs = generate_jobs(rng, count=60)
    applications = generate_applications(
        rng, candidates, jobs, count=1200
    )

    datasets = {
        "candidates": candidates,
        "jobs": jobs,
        "applications": applications,
    }

    if output_dir is not None:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for name, records in datasets.items():
            write_jsonl(records, output_path / f"{name}.jsonl")

    return datasets


def main():
    parser = argparse.ArgumentParser(
        description="Generate deterministic synthetic resume matching data."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed (default: 42)",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for generated JSONL files.",
    )

    args = parser.parse_args()

    datasets = generate_dataset(
        seed=args.seed,
        output_dir=args.output_dir,
    )

    for name, records in datasets.items():
        print(f"Generated {len(records)} {name} records.")

    print(f"Output directory: {args.output_dir.resolve()}")
    print("Dataset generation completed successfully!")


if __name__ == "__main__":
    main()
