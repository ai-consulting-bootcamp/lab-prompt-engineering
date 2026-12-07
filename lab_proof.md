# Prompt Engineering Lab

Ironhack — AI Consulting & Integration
Week 2, Day 1

## 1. Lab Goal

Improve AI-generated responses through systematic
testing, evaluation and iterative prompt refinement.

Three tasks were investigated:

- Sentiment Analysis
- Product Description
- Data Extraction

Model: GPT-4o-mini

## 2. Implementation

[Complete Jupyter Notebook](./prompt_engineering_lab.ipynb)

The notebook contains all prompts, Python code,
test runs, outputs, failure analyses and evaluation results.

Techniques used:

- Zero-shot prompting
- Explicit instructions
- Structured output
- Few-shot prompting
- Step-by-step instructions
- Iterative refinement
- Automatic prompt improvement
- Temperature experimentation

## 3. Example Input and Evidence

Task: Data Extraction (V3)

Input:

"I ordered item #12345 on March 15th.
The delivery was fast but the packaging was damaged."

Final output:

```json
{
    "item_number": "#12345",
    "order_date": "March 15th",
    "delivery_speed": "fast",
    "packaging_condition": "damaged"
}
```

Evaluation:

- Total responses: 15
- Unique responses: 1
- Exact-match consistency: 100%
- JSON validity: 100%
- Extraction accuracy: 100%

## 4. Final Results

### Exact-Match Consistency

| Task | V1 | V2 | V3 |
|---|---:|---:|---:|
| Sentiment Analysis | 20% | 100% | 100% |
| Data Extraction | 13.3% | 100% | 100% |
| Product Description | 6.7% | 6.7% | 6.7% |

### Final Quality Metrics

| Metric | Result |
|---|---:|
| Sentiment accuracy | 100% |
| Extraction accuracy | 100% |
| JSON validity | 100% |
| Product format compliance | 100% |
| Product length compliance | 100% |

### Additional Optimization

Product Description V4 at temperature 0.0:

- Exact-match consistency: 100%
- Format compliance: 100%
- Length compliance: 100%

All final consistency tests used 15 runs per version.

## 5. Failure and Limitations

Product descriptions sometimes contained unsupported
product characteristics, even after prompt refinement.

For example, the model assumed that a Bluetooth
speaker was portable without receiving this information.

Lowering the temperature improved repeatability
but did not eliminate unsupported claims.

Most consistency tests used the same input repeatedly.
The results therefore do not guarantee equally strong
performance on unfamiliar inputs.

## 6. Reusable Lessons

- Define clear instructions and output requirements.
- Test prompts repeatedly before using them in production.
- Evaluate new prompt versions before replacing old ones.
- Choose evaluation metrics that match the task.
- Separate consistency from factual accuracy.

My main takeaway:

Temperature controls randomness, not truth.

Reliable AI outputs require systematic testing,
evaluation and continuous refinement.