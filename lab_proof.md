# Lab Proof – M2.01 Prompt Engineering Lab

**Student:** Mariana Malpartida
**Main file:** [`prompt_engineering_lab.ipynb`](./prompt_engineering_lab.ipynb) (all code, outputs and observations)
**Model:** `gpt-4o-mini` · **Temperature:** 1.0 for every version (so improvements come from the prompts, not from lowering randomness)

---

## 1. Lab goal and the artifact I changed

**Goal:** fix TechFlow Solutions' chatbot prompts so they give reliable, usable answers for three tasks: sentiment analysis, product descriptions, and data extraction. The target is more than 80% consistency across 15 runs.

**Artifact changed:** the three prompts, improved in versions:

| Task | v1 (given by the lab) | v2 (Part 3) | Final (Part 4–5) |
|---|---|---|---|
| Sentiment | `sentiment_prompt_v1` | `sentiment_prompt_v2`: allowed labels, one word | `SENTIMENT_V3_1_TEMPLATE`: few-shot (5 examples) |
| Product description | `product_prompt_v1` | `product_prompt_v2`: 50–100 words, plain paragraph, no invented specs | `PRODUCT_V3_TEMPLATE`: few-shot + Headline/Description structure |
| Data extraction | `extraction_prompt_v1` | `extraction_prompt_v2`: JSON only, 4 fixed fields | `EXTRACTION_V3_1_TEMPLATE`: Chain-of-Thought + `Reasoning:` / `JSON:` format |

**How I measured consistency.** The lab does not define this metric, so I chose one:
- A run only counts if it first meets the client's requirements. For example, sentiment must be exactly one of `positive`, `negative`, `neutral`, and extraction must be valid JSON with 4 named fields.
- Consistency = % of all runs that are valid and equal to the most common valid result.
- Helpers: `run_multiple()` runs a prompt n times in parallel; `consistency()` and the `*_key` functions apply the rules above.

---

## 2. One run: input and evidence

**Run:** the final extraction prompt (v3.1) on the lab's feedback, 15 runs (Step 13).

**Input:**
```
I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged.
```

**Evidence (notebook output):**
```
Extraction – 15 runs
Distinct outputs: 13 / 15        ← the reasoning text differs between runs
Task match: {'runs': 15, 'valid_%': 100.0, 'unique_valid': 1, 'consistency_%': 100.0}
```
The reasoning text was different in 13 of 15 runs, but the extracted JSON was the same in all 15.

**Improvement across versions (Step 13, 15 runs each, lab inputs):**

| Task | v1 | v2 | Final |
|---|---|---|---|
| Sentiment | 0% | 100% | **100%** |
| Product | 0% | 100% | **100%** |
| Extraction | 0% | 100% | **100%** |

**Harder inputs (my extra tests, because v2 already reached 100% on the lab inputs):**

| Test | v2 | v3 | Final |
|---|---|---|---|
| Sentiment: 4 hard cases + 4 variations | 4/4 hard cases | Negation dropped to 66.7% | 8/8 at 100% |
| Extraction: 3 hard cases + 3 variations | 1/3 correct | 3/3 hard, 2 variations failed | 6/6 at 100% |

A regression check on the final prompts passed all 7 earlier hard cases.

---

## 3. Final output

One final extraction answer:
```
Reasoning:
1. Order number: 12345 (removed leading "#").
2. Order date: March 15th (mentioned explicitly).
3. Delivery speed: fast (mentioned as fast).
4. Packaging condition: damaged.

JSON:
{
  "order_id": "12345",
  "order_date": "March 15th",
  "delivery_speed": "fast",
  "packaging_condition": "damaged"
}
```

For comparison, a typical v1 answer to the same input was a Markdown list with an intro sentence. The field names changed between runs ("Order Number", "Order Item", "Item Ordered"). It was 0% valid.

---

## 4. Failures and limitations

**Failure I found and fixed: few-shot made sentiment worse.**
- Message: "Not bad at all for the price."
- v2 (no examples): 15/15 positive.
- v3 (4 examples): 10 positive / 5 neutral, which is 66.7%, below the target.
- Cause: none of the examples showed a lukewarm positive.
- Fix (v3.1): I added one example ("It's not perfect, but I'm happy with it." → positive). Result: 30/30 positive.

**Limitations that remain:**
- **Unverified claims in product descriptions.** The prompts invent no numbers (0 in every test), but the descriptions still claim things nobody gave the model, such as "ergonomic design" and "hours of use". My checks only catch format and numbers. Content claims need a human review or an LLM-as-judge.
- **Repeated headlines.** Many product headlines start with "Effortless Navigation…" (format rigidity bias).
- **What caused the CoT gain.** In extraction, most of the v2 → v3 gain came from the "missing data = unknown" rule inside the CoT steps, not from reasoning alone. I did not isolate the two.
- **Cost of CoT.** CoT extraction answers are about 4× longer than v2 (42 vs 11 words on average).
- **Small samples vary.** The same prompt scored 93.3% and 66.7% in two batches of 15 runs, so 15 runs is still a small sample.

---

## 5. Reusable rule for my next lab

**Define what a valid answer is before you measure consistency, and test beyond the given input.**

A prompt can fail the same way every time and still score 100% on a plain consistency check, as v1 did with my first metric. The lab's single test input also hid real problems: the language switch, the few-shot regression, the lost "ORD-" prefix and positivity bias. Hard cases, variations and a regression check revealed them.

---

### Where to find each rubric item in the notebook

| Rubric | Notebook section |
|---|---|
| Steps 1–2: setup and v1 prompts | Part 1 |
| Steps 3–5: 5/10/15 runs and failure analysis | Part 2, "Step 5 – Failure Analysis" table |
| Steps 6–8: v2 rewrites | Part 3 + v1 vs v2 comparison |
| Step 9: few-shot | Part 4, Steps 9 and 9b (v3.1 fix) |
| Step 10: Chain-of-Thought | Part 4, Step 10 + harder feedback test |
| Step 11: few-shot + structure | Part 4, Step 11 |
| Step 12: task variations | Part 5, Steps 12 and 12b (v3.1 extraction fix) |
| Step 13: final evaluation | Part 5, Step 13 (table, chart, regression check, conclusions) |
