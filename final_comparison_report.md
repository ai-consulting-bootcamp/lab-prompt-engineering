# Prompt Engineering Lab — Final Comparison Report

The report compares the original zero-shot prompts with the constrained
and few-shot versions using exact textual consistency.

| Task | Version 1: 15 runs | Version 2: 5 runs | Version 3: 15 runs |
|---|---:|---:|---:|
| Sentiment Analysis | 27% | 100% | 100% |
| Product Description | 7% | 20% | 7% |
| Data Extraction | 7% | 60% | 100% |

## Observations

- Exact labels and fixed fields improved sentiment and data extraction most strongly.
- Product descriptions remain variable because creative wording changes even when the structure is constrained.
- The original prompts frequently produced unsupported product specifications.
- Exact textual matching is a strict metric; semantic similarity is not counted as a match.

## Evidence

- `step3_baseline_runs_v1.json` — five-run baseline responses.
- `step4_5_baseline_runs_v1.json` — ten- and fifteen-run baseline responses.
- `step6_8_improved_runs_v2.json` — constrained prompt responses.
- `step9_11_final_runs_v3.json` — few-shot and structured 15-run responses.
- `step12_task_variations.json` — variation test responses.
