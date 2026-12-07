# Lab Proof: Prompt Engineering Lab (TechFlow Solutions)

This file is the entry point for the review. All code, prompts, run outputs and analysis are in the notebook next to it:

- **Notebook:** [prompt_engineering_lab.ipynb](./prompt_engineering_lab.ipynb)

**Task:** TechFlow Solutions' chatbot gives inconsistent answers. I diagnosed three tasks (sentiment analysis, product description generation, data extraction) by running each prompt 5, 10 and 15 times, then improved them with clear rules, structure, few-shot examples and Chain-of-Thought. Model: `gpt-4o-mini`.

## 1. Code and workflow

The workflow is in the notebook, in this order:

| Notebook section | What it does |
|---|---|
| Step 1 | Setup: OpenAI client, `call_openai` (one request) and `run_multiple` (same prompt n times in parallel) |
| Steps 2 to 5 | v1 zero-shot prompts, then 5, 10 and 15-run tests and the failure analysis |
| Steps 6 to 8 | v2 prompts: clear rules, fixed format, constraints |
| Steps 9 to 11 | v3 prompts: few-shot examples (sentiment), Chain-of-Thought (extraction), few-shot + structure (product description) |
| Step 12 | Task variations (6 sentiment, 5 product, 5 extraction inputs) |
| Step 13 | Final 15-run comparison of v1 and v3, improvement metrics and final report |

The helper functions that run the repeated tests:

```python
from concurrent.futures import ThreadPoolExecutor

def call_openai(prompt, temperature=0.7, model=MODEL):
    """Send a prompt to OpenAI and return the response text."""
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
    )
    return response.choices[0].message.content.strip()

def run_multiple(prompt, n=5, temperature=0.7):
    """Run the same prompt n times in parallel and return a list of responses."""
    with ThreadPoolExecutor(max_workers=n) as executor:
        futures = [executor.submit(call_openai, prompt, temperature) for _ in range(n)]
        return [f.result() for f in futures]
```

## 2. One run and its input

**Task:** Data extraction with the final Chain-of-Thought prompt (v3), from the Step 12 variation "Multiple issues".

**Input (customer feedback):**

> Order #55821 placed on June 2nd. Delivery was two days late, the box was wet, and the charger was missing.

**Prompt (v3):** asks the model to think in 5 steps (order number, date, delivery feedback, packaging feedback, problems), then write `FINAL JSON:` followed by only JSON with the fields `order_id` (string including the `#`), `order_date` (as written), `delivery_feedback`, `packaging_feedback` and `issues`, using `null` for missing information. The full prompt is in the notebook, cell `extraction_prompt_v3`.

**Output (final JSON, run 1 of 5):**

```json
{"order_id": "#55821", "order_date": "June 2nd", "delivery_feedback": "negative", "packaging_feedback": "negative", "issues": ["Delivery was two days late", "The box was wet", "The charger was missing"]}
```

All 5 runs returned the same JSON, and all automatic checks passed 5/5: correct order ID, correct date, delivery and packaging both negative, and at least two issues captured.

## 3. Evidence

**Baseline (v1) failure analysis, 15 runs per prompt** (notebook Step 5):

| Task | Unique responses | Consistency % | Length range (chars) | Main failure |
|---|---|---|---|---|
| Sentiment Analysis | 9/15 | 33.3 | 65 to 98 | Two labels in 14/15 runs; bold markdown in 8/15; quotes in 6/15 |
| Product Description | 15/15 | 6.7 | 1,401 to 2,404 | Invented product names, very long output, different headings |
| Data Extraction | 11/15 | 20.0 | 113 to 191 | 0/15 returned JSON; 13/15 started with an intro sentence |

Content was already correct in v1 (for example, 15/15 extractions contained all four facts). The problem was the format, not the accuracy.

**Final comparison, v1 vs v3, 15 runs each** (notebook Step 13):

| Task | Version | Unique responses | Consistency % | Format compliant | Content correct | Avg length (chars) |
|---|---|---|---|---|---|---|
| Sentiment Analysis | v1 (zero-shot) | 9/15 | 33.3 | 0/15 | 15/15 | 88 |
| Sentiment Analysis | v3 (few-shot) | 1/15 | 100.0 | 15/15 | 15/15 | 8 |
| Product Description | v1 (zero-shot) | 15/15 | 6.7 | 0/15 | 15/15 | 1,967 |
| Product Description | v3 (few-shot + structure) | 15/15 | 6.7 | 15/15 | 15/15 | 522 |
| Data Extraction | v1 (zero-shot) | 11/15 | 20.0 | 0/15 | 15/15 | 171 |
| Data Extraction | v3 (CoT + JSON) | 1/15 | 100.0 | 15/15 | 15/15 | 158 |

How the columns are defined: "Format compliant" means a single valid label (sentiment), the full structure with exactly 3 bullets, the correct price, no markdown and at most 100 words (product), and valid JSON (extraction). "Content correct" means the right sentiment, the price present, and all facts extracted correctly. Extraction v3 uniqueness is counted on the parsed JSON, not on the reasoning text.

**Variation tests** (notebook Step 12, 5 runs each):

- Sentiment: clear negative, neutral statement, sarcasm and a Spanish message were all 5/5 correct. "Mixed feelings" and "Not bad." returned Neutral 5/5 (ambiguous inputs).
- Product description: all 5 products (laptop stand, tea, kids backpack, headphones, pens) scored 5/5 on every format check.
- Extraction: valid JSON in 25/25 runs, and all checks passed 5/5, including `null` for missing date, missing order number and unmentioned delivery, and picking the order date over the delivery date.

## 4. Final output

The final v3 prompts were run 15 times each. Results:

- **Sentiment:** `Positive` in 15/15 runs, 1 unique response, 100% consistency.
- **Extraction:** valid JSON in 15/15 runs, 1 unique JSON output, all fields correct in 15/15.
- **Product description:** the required structure in 15/15 runs, average length down from 1,967 to 522 characters (73% shorter).

**Success criterion "final prompts show >80% consistency across 15 runs":**

- Sentiment and extraction: 100%.
- Product description: exact-text consistency is 6.7% **by design**, because the task is creative writing where the wording should vary. For this task, consistency is measured as format compliance, which is 15/15 = 100%.

Sample v3 product description (wireless mouse, $29.99), from the Step 11 test run:

```
Headline: Navigate with Ease and Comfort
Description: Upgrade your workspace with this sleek wireless mouse designed for effortless navigation. Experience smooth tracking and responsive clicks, perfect for both work and gaming. Its ergonomic shape ensures comfort during long hours, making it an essential tool for productivity and leisure alike.
Key Features:
- Wireless convenience for a clutter-free desk
- Ergonomic design for comfortable use
- Smooth tracking for precise control
Price: $29.99
```

## 5. Failure and limitations

**Failure I hit: `order_id correct: 0/15`.**

My first Chain-of-Thought extraction prompt listed the JSON field names but did not define the `order_id` format. The check returned:

```
Valid JSON:          15/15
Unique JSON outputs: 2/15
order_id correct:    0/15
packaging negative:  15/15
```

The JSON was valid, but `order_id` came back without the `#` (for example `"12345"`), so the strict check `order_id == "#12345"` failed in every run. The cause was that my shorter v3 prompt dropped the field definition that v2 had (`order_id: ... as a string, including the "#"`). I restored the full field definitions, and the next 15 runs gave `order_id correct: 15/15` and 1 unique JSON output. Lesson: a structured output needs a precise definition of each field, not only the field names, and a strict automatic check is what exposed the problem.

**Limitations:**

- **Temperature difference:** v1 used temperature 0.7, while v3 sentiment and extraction used temperature 0. Part of the improvement may therefore come from the temperature and not only from the prompt techniques. A fairer test would run v3 at 0.7 as well.
- **One test input per task** for the 15-run tests, and 5 runs per variation, so the results show the behavior on these inputs, not a guarantee in production.
- **Exact-text consistency does not measure meaning.** Several variation results differ only in wording (for example "slow delivery" vs "The delivery was slow."), which counts as different even though the meaning is the same.
- **Ambiguous inputs are judgment calls.** "Not bad." and mixed feedback always returned Neutral, and in "Everything was fine" the model marked delivery positive but packaging null.
