# Lab Proof — Prompt Engineering Lab

## Goal and artifact

This lab improves three customer-service prompts through repeated testing:
sentiment classification, product description generation, and data extraction.
The main artifact is [`prompt_engineering_lab.py`](./prompt_engineering_lab.py).

## Evidence and final output

The final 15-run results are in [`step9_11_final_runs_v3.json`](./step9_11_final_runs_v3.json).
The task variation results are in [`step12_task_variations.json`](./step12_task_variations.json).
The complete comparison is in [`final_comparison_report.md`](./final_comparison_report.md).

| Task | Version 1: 15 runs | Version 3: 15 runs |
|---|---:|---:|
| Sentiment Analysis | 27% | 100% |
| Product Description | 7% | 7% |
| Data Extraction | 7% | 100% |

## Limitation

Exact text matching is strict for creative product descriptions, so different but useful descriptions count as inconsistent. The prompts also cannot guarantee factual product specifications when the input provides only a product name and price.

## Reusable rule

Test prompts repeatedly, measure the failure pattern, then change one prompt variable at a time with explicit output constraints.
