# Lab M2.01 — Prompt Engineering

**Author:** Soma Deb Das
**Course:** Ironhack — AI Consulting & Integration
**Model:** GPT-4o mini
**Status:** Completed

## 1. Goal and Deliverable

The objective of this lab was to develop reliable prompts through systematic testing, failure analysis, iterative refinement and empirical evaluation.

Three AI tasks were evaluated:

- Sentiment analysis
- Product description generation
- Structured data extraction

**Main artifact:** [Prompt Engineering Notebook](prompt_engineering_lab.ipynb)

## 2. Experimental Methodology

- Created initial zero-shot prompts (V1).
- Conducted repeated baseline tests with 5, 10 and 15 runs.
- Identified output inconsistency and failure patterns.
- Introduced explicit instructions, formatting and constraints (V2).
- Applied few-shot prompting and Chain-of-Thought techniques (V3).
- Evaluated task variations.
- Validated final prompts across 15 independent runs per task.
- Conducted additional product prompt refinements.

The model and temperature of 0.7 were maintained throughout the core experiments.

## 3. Evidence of an Actual Run

**Task:** Structured data extraction

**Input:**

> I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged.

**Final output:**

```json
{
    "item_id": "#12345",
    "order_date": "March 15",
    "delivery_speed": "fast",
    "packaging_condition": "damaged"
}
```

The final extraction prompt achieved 100% JSON validity, schema adherence and extraction accuracy across 15 independent runs.

Supporting evidence:

- [Final sentiment runs](results/final_sentiment_15_runs.csv)
- [Final extraction runs](results/final_extraction_15_runs.csv)
- [Final controlled product runs](results/product_v3_controlled_15_runs.csv)

## 4. Final Results

| Metric | Sentiment | Product | Extraction |
|---|---:|---:|---:|
| Independent runs | 15 | 15 | 15 |
| Successful runs | 15 | 15 | 15 |
| Exact-output consistency | 100% | 6.67% | 100% |
| Structural adherence | 100% | 100% | 100% |
| Core-content consistency | 100% | 100% | 100% |
| Task-specific accuracy | 100% | 100% | 100% |
| Joint quality adherence | 100% | 100% | 100% |

These results apply to the original evaluation inputs and the best-performing selected prompts.

Product accuracy refers to correct product name and price. Product factual grounding was assessed separately through manual review.

Product descriptions retained natural wording variation while maintaining consistent structure and core information.

All three selected prompts exceeded the required 80% structural and core-content consistency threshold.

## 5. Improvement Over Baseline

- Sentiment exact-output consistency improved from 33.33% to 100%.
- Extraction exact-output consistency improved from 40% to 100%.
- Product structural adherence improved from 0% to 100%.
- Product overall length adherence improved from 0% to 100% after controlled-generation refinement.

Supporting evidence:

- [Baseline failure analysis](results/baseline_comprehensive_failure_analysis.csv)
- [Comprehensive V1–V3 comparison](results/step13_comprehensive_comparison.csv)
- [Final consistency improvements](results/step13_consistency_improvement.csv)
- [Controlled product evaluation](results/product_v3_controlled_final_metrics.csv)
- [Best final prompt performance](results/best_final_prompt_performance.csv)

## 6. Failure and Limitations

The initial extraction prompt incorrectly interpreted item identifiers as order identifiers in multiple runs. Explicit field definitions and structured reasoning addressed this issue on the baseline input.

Product descriptions initially contained unsupported technical and subjective marketing claims. Controlled generation improved factual grounding by restricting the permitted information.

However, unsupported claims reappeared when the controlled product prompt was adapted to different products.

The additional variation tests achieved 100% automated structural adherence but failed strict factual grounding under manual assessment.

This demonstrates that reliability on a specific input does not guarantee generalisation.

Supporting evidence:

- [Task variation results](results/step12_task_variation_results.csv)
- [Final controlled product variations](results/final_controlled_product_variations.csv)

## 7. Reusable Learning Rule

Define explicit output requirements and permitted facts before introducing additional constraints.

Measure consistency, correctness and factual grounding independently. Validate prompts across repeated runs and diverse inputs before deploying them in production.

## 8. Reproducibility

The notebook contains the prompts, testing functions, experimental results and evaluation logic.

An OpenAI API key must be configured locally as an environment variable. Credentials are excluded from version control.

All historical experimental results are retained to demonstrate the complete prompt engineering process.

## 9. Conclusion

All 13 mandatory lab steps were completed.

The experiments demonstrated measurable improvements through systematic testing, few-shot prompting, structured reasoning and controlled generation.

The selected prompts achieved 100% joint quality adherence on their respective original 15-run evaluation inputs. Generalisation limitations were identified and documented transparently.
