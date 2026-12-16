
import json
import re
from pathlib import Path


# Load taxonomy.json from the project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]
TAXONOMY_PATH = PROJECT_ROOT / "data" / "taxonomy.json"

with open(TAXONOMY_PATH, "r", encoding="utf-8") as file:
    TAXONOMY = json.load(file)


def extract_skills(text: str) -> dict:
    """
    Extract skills from text and return canonical skills
    along with the original aliases found.
    """

    if not isinstance(text, str) or not text.strip():
        return {
            "canonical_skills": [],
            "matched_aliases": []
        }

    canonical_skills = set()
    matched_aliases = set()

    for canonical, aliases in TAXONOMY.items():

        # Include the canonical name itself as a searchable alias
        all_aliases = set(aliases)
        all_aliases.add(canonical)

        # Match longer aliases first
        for alias in sorted(all_aliases, key=len, reverse=True):

            pattern = (
                r"(?<![A-Za-z0-9_+#.])"
                + re.escape(alias)
                + r"(?![A-Za-z0-9_+#.])"
            )

            matches = re.finditer(pattern, text, re.IGNORECASE)

            for match in matches:
                canonical_skills.add(canonical)
                matched_aliases.add(match.group(0))

    return {
        "canonical_skills": sorted(canonical_skills),
        "matched_aliases": sorted(matched_aliases, key=str.lower)
    }
