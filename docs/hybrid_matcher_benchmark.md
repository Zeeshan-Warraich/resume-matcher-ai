# Hybrid Matcher Benchmark

## Overview

Compared the baseline keyword ranker against the hybrid matcher
using the frozen Week 2 Golden Evaluation Set.

- Dataset records: 120
- Job groups: 4
- Baseline: Mandatory skill keyword coverage
- Hybrid: Mandatory skills, preferred skills, TF-IDF similarity,
  and experience alignment

## Results

| Ranker | Precision@5 | NDCG@10 |
|---|---:|---:|
| Baseline | 1.0000 | 0.9567 |
| Hybrid Matcher | 1.0000 | 1.0000 |

## Analysis

The hybrid matcher improved NDCG@10 by 0.0433 while
maintaining Precision@5 at 1.0000.

This indicates better ordering of candidates according
to graded relevance labels.

## Evaluation Limitations

- The evaluation contains only four job groups.
- Required experience levels are not available in the
  dataset, so experience alignment uses a neutral score.
- Job text is represented using required and preferred skills
  rather than complete job descriptions.
- Results should not be treated as production-scale evidence.

## Conclusion

The hybrid matcher achieved better ranking quality than
the baseline on the frozen evaluation dataset.