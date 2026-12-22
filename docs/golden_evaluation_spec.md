
# Golden Evaluation Set — Specification

## 1. Relevance Labeling Rubric

| Score | Label | Definition |
|---|---|---|
| 3 | Ideal Shortlist | Meets nearly all mandatory skills and has relevant project or work experience. |
| 2 | Strong Match | Meets most mandatory skills but misses a few requirements. |
| 1 | Adjacent / Stretch | Has transferable skills but lacks important role-specific experience. |
| 0 | Hard Negative | Has a similar job title but lacks the core technical skills required. |

### Reviewer Guidelines
- Judge candidates against job requirements, not job titles.
- Focus on mandatory skills before preferred skills.
- Consider relevant projects for fresh graduates.
- Do not assume skills that are not mentioned.
- Use the same rubric for every candidate.
- Two reviewers should agree on at least 85% of labels.


## Dataset Version and Freeze Record

- Dataset version: v1.0
- Dataset file: data/evaluation/golden_pairs.jsonl
- Total candidate-job pairs: 120
- Role families: Backend, AI/ML, Frontend, Data
- Hard negatives: 24 (20%)
- Fresh graduates: 72
- Experienced candidates: 48
- Short resumes: 60
- Long resumes: 60
- Unique resume texts: 120

### SHA-256 Checksum

`98510efc6d15bf0dcc8169b4172f19456002d4fa21270bb8a809411bbdeebd76`

### Freeze Status

Frozen for Week 3 evaluation experiments.

Any future changes must create a new dataset version and checksum rather than silently modifying v1.0.

Independent second-reviewer agreement (85% target): Pending.
