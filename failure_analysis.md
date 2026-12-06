# Failure Analysis — TechFlow Solutions Prompt Engineering Lab

## 1. Objective

The objective of this experiment was to identify inconsistencies and failure patterns in three original zero-shot prompts:

1. Sentiment analysis
2. Product description generation
3. Data extraction

Each prompt was tested 15 times using the same input and the same model configuration.

**Model:** `gpt-5.6-luna`  
**Reasoning effort:** Medium  
**Total requests in this experiment:** 45

## 2. Results summary

| Task | Runs | Observed result | Main finding |
|---|---:|---|---|
| Sentiment analysis | 15 | 15 returned `positive` | Consistent for the tested positive input |
| Product description | 15 | All outputs relevant | Variable structure, wording and length |
| Data extraction | 15 | All outputs captured the main information | Inconsistent JSON schema and data types |

## 3. Detailed failure analysis

### Task 1 — Sentiment analysis

**Input:**  
"I love this product! It works perfectly and arrived on time."

**Result:** 15 out of 15 responses returned `positive`.

**Consistency:** 100% exact agreement for this input.

**Observed failure:** No inconsistency was observed in this test.

**Limitation:** Only one clearly positive message was tested. The experiment does not establish whether the prompt can reliably distinguish negative, neutral or mixed sentiment.

**Improvement opportunity:** Test additional sentiment categories and introduce explicit output constraints and examples.

### Task 2 — Product description generation

**Input:** Urban commuter backpack, water-resistant recycled polyester, 20-litre capacity, padded laptop compartment, multiple pockets and adjustable straps.

**Result:** All 15 responses produced relevant product descriptions.

**Observed failure patterns:**

- Different headings and opening sentences.
- Variable paragraph and bullet-point structures.
- Inconsistent length and marketing tone.
- Additional details not explicitly supplied in the input, such as water bottles, cycling, campus use and environmental claims.

**Limitation:** The original prompt did not specify a fixed structure, word count or strict factual boundaries.

**Improvement opportunity:** Define a consistent structure, length, tone and requirement to use only the supplied product information.

### Task 3 — Data extraction

**Input:** Customer feedback about TechFlow X200 headphones, including purchase timing, positive sound-quality feedback, a charging issue, support contact and a replacement request.

**Result:** The main information was generally extracted correctly across all 15 responses.

**Observed failure patterns:**

- Inconsistent field names, such as `purchase_time` and `purchase_timeframe`.
- Different representations of support contact information.
- Different names for the customer request, such as `requested_resolution` and `customer_request`.
- Boolean values in some responses and descriptive text in others.

Seven of the 15 responses used the same set of field names as the dominant schema in the first run. The remaining eight used alternative field structures.

**Limitation:** The original prompt requested JSON but did not define mandatory field names, required fields or data types.

**Improvement opportunity:** Define an exact JSON schema, mandatory keys, fixed value types and rules for missing information.

## 4. Comparison and priorities

| Task | Main problem | Improvement priority |
|---|---|---|
| Sentiment analysis | Insufficient category testing | Medium |
| Product description | Variable structure and unsupported details | High |
| Data extraction | Unstable schema and data types | Very high |

Data extraction is the highest priority because inconsistent field names and types can prevent downstream software from reliably processing the output.

Product descriptions require stronger formatting and factual constraints. Sentiment analysis requires broader testing before its reliability can be established.

## 5. Conclusion

The repeated-run experiment demonstrated that a prompt can produce apparently successful results while still having reliability problems.

The sentiment prompt was consistent for the single positive input tested. The product description prompt generated relevant content but varied in structure and introduced some unsupported details. The data extraction prompt captured the main information but failed to maintain a consistent schema.

The results show why prompts should be evaluated through repeated testing rather than relying on a single successful response.

## 6. Reusable prompt engineering rule

**Define measurable output requirements before testing.**

For classification, specify the permitted categories and exact output format. For generation, specify structure, length and factual boundaries. For extraction, define the exact schema, field names and data types.

Change one prompt variable at a time and compare the results against the original baseline.

## 7. Evidence files

- `prompt_engineering_lab.py` — Python script used for testing.
- `baseline_5_runs.json` — Five-run experiment results.
- `baseline_10_runs.json` — Ten-run experiment results.
- `baseline_15_runs.json` — Fifteen-run experiment results.
- `failure_analysis.md` — This analysis report.
