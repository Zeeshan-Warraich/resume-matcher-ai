# Resume Matcher AI

A project for building an AI-powered resume matching system. This repository currently contains the initial project structure and a reproducible synthetic dataset generator.

## Project Structure

```text
resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── taxonomy/
│       ├── ranking/
│       ├── safety/
│       └── api/
├── tests/
├── data/
│   └── synthetic/
├── requirements.txt
├── .env.example
└── README.md
```

## Requirements

- Python 3.14+
- pip

## Setup

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/Zeeshan-Warraich/resume-matcher-ai.git
   cd resume-matcher-ai
   ```

2. Create and activate a virtual environment, then install dependencies:

   **Windows PowerShell:**

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Generate the synthetic dataset:

   ```bash
   python src/matcher/data_gen.py
   ```

## Synthetic Dataset

The generator creates three JSONL datasets:

- `candidates.jsonl` — 300 synthetic candidates.
- `jobs.jsonl` — 60 synthetic job listings.
- `applications.jsonl` — 1,200 application outcomes.

The generator uses a fixed random seed by default, making the output reproducible.

To use a different seed:

```bash
python src/matcher/data_gen.py --seed 123
```

## Run Tests

```bash
python -m pytest tests/ -v
```

Tests cover dataset record counts, reproducibility, record structure, application outcomes, and JSONL validity.

## Development Notes

- All generated records are synthetic.
- No real candidate or applicant information is used.
- Generated JSONL files are excluded from Git.
- No paid API keys are required for the initial setup.
