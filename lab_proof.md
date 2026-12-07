
# Lab Proof — Prompt Engineering

**Author:** Ha Son Phuong
**Date:** December 7, 2026
**Course:** Ironhack AI Consulting & Integration Bootcamp

## 1. Lab Goal and Artifact

The objective of this lab was to investigate how different
prompt engineering techniques affect the consistency,
accuracy and reliability of AI-generated responses.

I selected luxury watch e-commerce as my business scenario
and developed three generations of prompts for sentiment
analysis, product description generation and data extraction.

My implementation uses GPT-4o-mini, Python and Jupyter Notebook.

**Main artifacts:**

- [Implementation notebook](prompt_engineering_lab.ipynb)
- [Comprehensive evaluation report](evaluation_report.md)

## 2. Experimental Input and Evidence

One of my original sentiment analysis inputs was:

> The product is great, but the delivery took too long.

From a customer service perspective, I classified this
feedback as Negative because it contains an actionable
complaint despite the customer's satisfaction with the product.

The initial V1 prompt produced different response formats.

After introducing explicit classification rules and
output constraints in V2, all 15 responses returned
exactly "Negative".

Adding few-shot examples in V3 maintained this result
but did not produce further measurable improvements.

The final V3 experiment also achieved 100% strict
classification accuracy, consistency and format adherence.

**Evidence:**

- [Final sentiment evaluation](output/final_sentiment_evaluation.csv)
- [Sentiment comparison chart](output/final_sentiment_analysis_comparison.png)

## 3. Final Output

I collected 295 systematic experimental responses,
including successful and unsuccessful outputs.

| Metric | V1 | V2 | V3 | V3 Final |
|---|---:|---:|---:|---:|
| Sentiment consistency | 6.67% | 100% | 100% | 100% |
| Product structure adherence | 0% | 100% | 100% | 93.33% |
| Product extended pass rate | 0% | 60% | 46.67% | 40% |
| No detected generic phrases | 6.67% | 13.33% | 66.67% | 60% |
| JSON validity | 0% | 100% | 100% | 100% |
| Extraction field accuracy | 0% | 77.50% | 87.50% | 87.50% |
| Complete extraction pass rate | 0% | 0% | 0% | 0% |

V1 was evaluated against the final output requirements.
Its zero scores do not necessarily indicate a complete
lack of semantic understanding.

**Supporting files:**

- [All 295 experimental responses](output/master_experiment_results.csv)
- [Final comparison table](output/final_comparison_table.csv)
- [Final V3 raw responses](output/v3_final_results.json)
- [Task variation experiments](output/all_task_variations.csv)
- [Product description comparison](output/final_product_description_comparison.png)
- [Data extraction comparison](output/final_data_extraction_comparison.png)

## 4. Failure and Limitation

One persistent failure occurred during data extraction.

The customer described the purchase price as "like 70k".

Although my prompts explicitly instructed the model
to preserve approximate information, none of the
45 original-input V2, V3 and final V3 responses
returned the expected value "approximately 70000".

The model usually returned "70000", losing the
uncertainty expressed by the customer.

The complete record pass rate therefore remained at 0%,
despite achieving 100% JSON validity and an improvement
in field-level accuracy.

I also discovered that my initial product evaluation
incorrectly rejected valid Markdown headings because
of trailing whitespace.

I corrected this evaluation error and applied the
same validation criteria to both prompt versions.

These findings showed me that both AI outputs and
evaluation code require critical review.

## 5. Reusable Rule for Future Labs

Do not assume that a more advanced prompt is better.

Define measurable success criteria before testing,
preserve all experimental responses and compare
different versions under consistent conditions.

Where possible, change one experimental variable
at a time and test with unfamiliar inputs.

Distinguish between consistency, factual accuracy,
format adherence and actual business usefulness.

For real business applications, combine prompt
engineering with automated validation and
appropriate human oversight.

## Final Business Recommendation

- Sentiment analysis: Prefer the simpler V2 prompt
  for further testing.
- Product descriptions: Use V3 as an editorial
  drafting tool with validation and human review.
- Data extraction: Redesign the schema and improve
  validation before production integration.

The experiments remain exploratory because of the
limited number of distinct test inputs.
