# Lab Proof – M2.01 Prompt Engineering Lab

**Author:** Isata Dionne Koroma
**Course:** AI Consulting & Integration
**Module:** Week 2 – Day 1
**Date:** 7 December 2026
**Client:** TechFlow Solutions

## 1. Lab Goal and Artifact

The goal of this lab was to improve the reliability
and consistency of a customer service chatbot through
systematic prompt testing and iterative improvement.

The project addressed three tasks:

- Sentiment Analysis
- Product Description Generation
- Data Extraction

The implementation, experimental results, failure
analysis and final evaluation are documented in:

[Prompt Engineering Lab Notebook](./prompt_engineering_lab.ipynb)

## 2. Input, Test Run and Evidence

Model: gpt-4o-mini

Temperature: 0.7

Testing method: Repeated prompt execution across
5, 10 and 15 runs.

### Example: Data Extraction

Input:

"I ordered item #12345 on March 15th. The delivery
was fast but the packaging was damaged."

Version 3 used structured reasoning instructions,
explicit constraints and factual verification.

Actual output:

```json
{
  "item_number": "12345",
  "order_date": "March 15th",
  "delivery_speed": "fast",
  "packaging_condition": "damaged"
}
```

The final evaluation produced 15 identical responses
with 100% JSON validity and extraction accuracy.

## 3. Final Output and Improvement Metrics

### Exact-Match Consistency Across 15 Runs

| Task                | Version 1 | Version 2 | Version 3 |
| ------------------- | --------: | --------: | --------: |
| Sentiment Analysis  |    26.67% |      100% |      100% |
| Product Description |     6.67% |     6.67% |     6.67% |
| Data Extraction     |    13.33% |    86.67% |      100% |

### Final Task-Specific Performance

| Evaluation Metric             | Result |
| ----------------------------- | -----: |
| Sentiment Accuracy            |   100% |
| Product Structure Consistency |   100% |
| Product Length Compliance     |   100% |
| Product Price Accuracy        |   100% |
| JSON Validity                 |   100% |
| Data Extraction Accuracy      |   100% |

These results apply to the original baseline inputs.

Product descriptions achieved 100% structural
consistency despite variations in exact wording.

## 4. Failure and Remaining Limitations

Version 2 data extraction introduced the unsupported
year 2023 in 13 of 15 responses, despite achieving
100% JSON validity.

Version 3 resolved this issue on the baseline input
by explicitly prohibiting unsupported date components.

Task variation testing revealed further limitations:

- Mixed sentiment requires clearer classification rules.
- Product descriptions may contain unsupported claims.
- Arrival dates may be incorrectly classified as order dates.

A technical issue involving an invalidated API key
and a suspected Brotli compatibility problem was
also encountered.

The connection was restored using a replacement
API key and the following request header:

`extra_headers={"Accept-Encoding": "identity"}`

## 5. Reusable Rule for Future Labs

Always evaluate AI-generated responses for
consistency, format adherence and factual accuracy.

High consistency and valid output formatting
do not necessarily guarantee factual correctness.

Test prompts systematically, document observed
failures and improve instructions iteratively.

## Conclusion

The lab demonstrated how zero-shot prompting,
explicit constraints, few-shot examples and
structured reasoning can improve AI reliability.

Further testing and factual verification remain
necessary before production deployment.
