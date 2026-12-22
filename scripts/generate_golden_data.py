
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = ROOT / "data" / "evaluation" / "golden_pairs.jsonl"

RNG = random.Random(42)

ROLE_DATA = {
    "backend": {
        "required": ["python", "fastapi", "sql", "pytest"],
        "preferred": ["docker", "git"],
        "projects": [
            "a REST API for an e-commerce platform",
            "a task management backend",
            "a student management API",
            "an inventory tracking service",
            "a library management system",
            "a booking and reservation API"
        ],
        "tools": ["Git", "Postman", "SQLite", "PostgreSQL"],
        "resumes": {
            3: "Python developer with FastAPI, SQL, and Pytest experience.",
            2: "Python developer with SQL, Flask, and Pytest experience.",
            1: "Python data analyst familiar with Pandas and NumPy.",
            0: "Java developer with Spring Boot, Oracle, and Maven experience."
        }
    },
    "ai_ml": {
        "required": ["python", "scikit-learn", "pandas", "model-evaluation"],
        "preferred": ["pytorch", "mlflow"],
        "projects": [
            "a customer churn prediction model",
            "a house price prediction system",
            "a spam email classifier",
            "a sales forecasting model",
            "an image classification project",
            "a student performance prediction model"
        ],
        "tools": ["Jupyter", "NumPy", "Matplotlib", "Git"],
        "resumes": {
            3: "ML developer using Python, Scikit-learn, Pandas, and model evaluation.",
            2: "Python developer familiar with Pandas, NumPy, and basic model evaluation.",
            1: "Data analyst familiar with Excel, SQL, and Power BI.",
            0: "Java developer using Spring Boot, Oracle, and Maven."
        }
    },
    "frontend": {
        "required": ["javascript", "react", "html", "css"],
        "preferred": ["typescript", "next.js"],
        "projects": [
            "a responsive e-commerce website",
            "a personal portfolio website",
            "a weather dashboard",
            "a task tracking interface",
            "a restaurant landing page",
            "a product listing application"
        ],
        "tools": ["Git", "Figma", "Vite", "Bootstrap"],
        "resumes": {
            3: "Frontend developer with JavaScript, React, HTML, and CSS experience.",
            2: "Frontend developer with JavaScript, HTML, CSS, and Vue experience.",
            1: "UI designer familiar with Figma and basic HTML.",
            0: "Backend Java developer using Spring Boot, Oracle, and Maven."
        }
    },
    "data": {
        "required": ["python", "sql", "pandas", "power-bi"],
        "preferred": ["tableau", "statistics"],
        "projects": [
            "a retail sales dashboard",
            "a customer segmentation analysis",
            "a financial reporting dashboard",
            "a business performance report",
            "a data cleaning and visualization project",
            "a monthly sales analysis"
        ],
        "tools": ["Excel", "Jupyter", "Matplotlib", "Git"],
        "resumes": {
            3: "Data analyst using Python, SQL, Pandas, and Power BI.",
            2: "Python developer with SQL, Pandas, and Excel experience.",
            1: "Data analyst with SQL, Pandas, and Excel experience.",
            0: "Java developer using Spring Boot, Oracle, and Maven."
        }
    }
}

FRESH_GRADUATE_DETAILS = [
    "Completed practical coursework and university assignments.",
    "Built academic projects and documented the results.",
    "Collaborated with classmates on a final-year project.",
    "Applied technical concepts through independent practice.",
    "Completed hands-on labs and university projects."
]

EXPERIENCED_DETAILS = [
    "Worked on production features in a professional development team.",
    "Maintained existing applications and resolved software issues.",
    "Collaborated with engineers to deliver client-facing projects.",
    "Participated in code reviews, testing, and deployment activities.",
    "Contributed to technical documentation and sprint planning."
]


def generate_records():
    records = []
    pair_number = 1

    for role, details in ROLE_DATA.items():

        if role == "data":
            labels = [3] * 12 + [2] * 4 + [1] * 8 + [0] * 6
        else:
            labels = [3] * 12 + [2] * 8 + [1] * 4 + [0] * 6

        RNG.shuffle(labels)

        for index, label in enumerate(labels):

            experience = (
                "fresh_graduate" if index < 18 else "experienced"
            )

            length = "short" if index % 2 == 0 else "long"

            project = RNG.choice(details["projects"])
            tool = RNG.choice(details["tools"])

            if experience == "fresh_graduate":
                experience_detail = RNG.choice(FRESH_GRADUATE_DETAILS)
            else:
                experience_detail = RNG.choice(EXPERIENCED_DETAILS)

            resume = (
                 f"{details['resumes'][label]} "
                f"Built {project} using {tool}. "
                f"{experience_detail} "
                f"Completed candidate portfolio entry {pair_number}."
            )

            if experience == "fresh_graduate":
                resume += " Recent graduate seeking an entry-level opportunity."
            else:
                resume += " Brings hands-on professional industry experience."

            if length == "long":
                resume += (
                    f" Additional work involved {project}, "
                    f"with exposure to {tool} and project documentation. "
                    "Demonstrated problem-solving, collaboration, "
                    "testing, and communication skills."
                )

            record = {
                "pair_id": f"pair_{pair_number:03d}",
                "candidate_id": f"cand_{pair_number:03d}",
                "job_id": f"job_{role}_001",
                "role_family": role,
                "experience_band": experience,
                "resume_length": length,
                "resume_text": resume,
                "required_skills": details["required"],
                "preferred_skills": details["preferred"],
                "relevance_label": label
            }

            records.append(record)
            pair_number += 1

    return records


def main():
    records = generate_records()

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")

    print(f"Generated {len(records)} evaluation pairs.")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
