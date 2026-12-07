# Lab Proof — Prompt Engineering Lab (TechFlow Solutions chatbot)

## 1. Goal and artifact changed

**Goal:** turn three unreliable zero-shot prompts (sentiment classification, product description generation, data extraction) into prompts that are >80% consistent over 15 runs, and prove the improvement with measurements.

**Artifacts:**

| File | What it is |
|---|---|
| [`prompt_engineering_lab.ipynb`](./prompt_engineering_lab.ipynb) | All code and outputs: setup and helpers (Step 1), v1/v2/v3 prompts, 5/10/15-run tests, failure analysis, variations, final comparison (Steps 2–13) |
| [`results/v1_failure_analysis.csv`](./results/v1_failure_analysis.csv) | v1 consistency at 5, 10 and 15 runs |
| [`results/variations.csv`](./results/variations.csv) | v3 prompts on 10 task variations (Step 12) |
| [`results/final_comparison.csv`](./results/final_comparison.csv) | v1 vs v2 vs v3, 15 runs each (Step 13) |
| [`results/final_runs_sample.json`](./results/final_runs_sample.json) | Raw sample outputs of the final runs |
| [`results/json_mode_comparison.csv`](./results/json_mode_comparison.csv) | Extraction v1 / v2 / v2b / v3 with strict JSON parsing, isolating the effect of JSON mode (Step 8b) |

**Setup:** `gpt-4o-mini`, temperature 1.0 (the API default) for **every** version. Only the prompt changes between versions, so differences come from the prompts. `run_multiple()` sends N identical calls in parallel (thread pool, 8 workers). The API key is loaded from a local `.env` that is not committed.

**How consistency is measured** (`evaluate()` in the notebook):
- *Sentiment*: share of runs giving the most common normalised answer. Valid only if the answer is exactly `positive`, `negative` or `neutral`.
- *Product*: wording is meant to vary, so I compare the **format signature** (word band, bullet count, headline, price).
- *Extraction*: the canonical JSON of the extracted fields must be identical. Non-JSON output is compared by its exact wording.
- *Accuracy*: on top of consistency, each answer is checked against the expected answer.

## 2. Techniques applied (v1 → v2 → v3)

| Task | v1 (zero-shot) | v2 (clarity + format + constraints) | v3 (advanced) |
|---|---|---|---|
| Sentiment | "Classify this customer message" | Fixed label set, one lowercase word, no punctuation | **Few-shot**: 5 examples sent as chat turns, including sarcasm, a question and a lukewarm positive, plus label definitions |
| Product | "Create a product description for a wireless mouse…" | Structure (headline, 1 sentence, 3 bullets, price), 40–70 words, style rules, "no invented brands/specs" | **Few-shot + strict template**: 2 example descriptions as chat turns |
| Extraction | "Extract information from this feedback" | Named fields, JSON only, null for missing | **Chain-of-Thought**: a `reasoning` field with 5 numbered steps comes first, then enum-only fields, a date-format rule, an explicit rule for "mixed", and `response_format=json_object` |

## 3. One run with its input and evidence

**Input** (data extraction, the hardest task):
`"I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."`

**v1 failure analysis, 15 runs** (Step 5):

| Prompt | 5 runs | 10 runs | 15 runs | Unique (15) | Valid format | Main failure patterns |
|---|---|---|---|---|---|---|
| Sentiment v1 | 20% | 40% | 33% | 9 | 0% | Full sentences instead of a label; made-up categories ("Positive Feedback", "Customer Praise") |
| Product v1 | 60% | 50% | 73% | 3 | 0% | 238–306 words; invented brands (SwiftClick, AeroClick) and specs (2.4 GHz); bullet count 5 or 6 |
| Extraction v1 | 20% | 10% | 7% | 15 | 0% JSON | Never JSON; field names change every run; `#` kept or dropped; date not normalised |

The 5-run sample made product v1 look acceptable (60%). Only the larger samples showed how much the format varies, so 15 runs is my minimum for decisions.

**v1 output (one of 15, each different):**
```
Here is the extracted information from the customer feedback:
- **Order Number**: #12345
- **Order Date**: March 15th
- **Delivery Speed**: Fast ...
```

**v2 output (15/15 identical, but wrong):** `overall_sentiment` is `null` in every run, and the date is left as "March 15th". The output is consistent, but it misses a field. It is also **0% parseable with plain `json.loads()`**, because every answer is wrapped in a code fence.

**Isolating JSON mode** (Step 8b, 15 runs each, from [`results/json_mode_comparison.csv`](./results/json_mode_comparison.csv)). v2 deliberately used prompt wording only, so I added v2b: the same v2 prompt with only `response_format={"type": "json_object"}` switched on.

| Version | Strict JSON | Accuracy |
|---|---|---|
| v2: prompt asks for "only JSON" | 0% (15/15 code-fenced) | 0% |
| v2b: v2 + JSON mode, nothing else changed | **100%** | 0% |
| v3: + CoT + enums + rules | 100% | **100%** |

JSON mode fixes the *format*. CoT and the enum schema fix the *content*.

## 4. Final output

**Extraction v3** (Chain-of-Thought + enums + JSON mode), from the final run:
```json
{
  "reasoning": "The order number found is 12345. The order date provided is March 15th, which translates to 03-15 for the format required. The customer mentions that the delivery was fast. Regarding the packaging, it was specified as damaged. The positive point is the fast delivery, and the negative point is the damaged packaging. Since there are both positive and negative points, the overall sentiment is classified as mixed.",
  "order_id": "12345",
  "order_date": "03-15",
  "delivery_speed": "fast",
  "packaging_condition": "damaged",
  "overall_sentiment": "mixed",
  "issues": ["damaged_packaging"]
}
```

**Product v3:**
```
**Wireless Mouse: Navigate with Ease and Freedom**
Say goodbye to tangled cords and enjoy a seamless, ergonomic experience.
- Compact design perfect for travel and on-the-go use
- Responsive tracking for high precision on any surface
- Long battery life keeps you going for weeks without hassle
Price: $29.99
```

**Sentiment v3:** `positive` (15/15).

**Final comparison** (Step 13, 15 runs each, same input, from [`results/final_comparison.csv`](./results/final_comparison.csv)):

| Task | v1 consistency | v2 consistency | v3 consistency | v3 valid format | v3 accuracy |
|---|---|---|---|---|---|
| Sentiment | 40.0% | 100% | **100%** | 100% | 100% |
| Product description | 46.7% | 93.3% | **100%** | 100% | 100% |
| Data extraction | 6.7% | 100% (0% accurate) | **93.3%** | 100% | 93.3% |

All three final prompts are above the 80% target.

**Task variations** (Step 12, v3 prompts, 5 runs each):
- Sentiment: sarcasm gives negative 5/5, a question gives neutral 5/5, and a lukewarm positive gives positive 5/5 (after tuning).
- Product: headphones, a desk lamp and a "Mug, $9" input all follow the template 5/5.
- Extraction: a missing order ID gives `null`, a written year is kept, and missing delivery info gives `not_mentioned`. All 5/5 correct.

## 5. Failures and limitations I hit

1. **The examples overruled the instructions.** In my first run, the product rule said 50–90 words, but my two few-shot examples were about 45 words. The model copied the examples: format consistency was 93%, but only **6.7%** of outputs met the length rule. I fixed it by making the rule (40–70 words) match the examples.
2. **The metric hid a failure.** In my first scoring, all non-JSON extraction outputs counted as the same `INVALID_JSON` value, so v1 showed a fake **100%** consistency. I changed the scoring to compare free text by its wording, which gives the real 6.7%. Similarly, extraction v2 is 100% consistent but 0% accurate, so I added an accuracy column. My `parse_json()` helper also strips code fences, which made v2 show "100% valid JSON" when plain `json.loads()` parses 0%. I added a strict parse rate (Step 8b).
5. **v3 changed several things at once.** For extraction, v3 added CoT, enums and JSON mode in one step, against the lab's tip to change one variable at a time. The v2b run isolates JSON mode afterwards, but the separate effects of CoT and the enums are still mixed together.
3. **A hallucination remains.** Extraction v3 still sometimes outputs `"2023-03-15"`, a year that is not in the text, even with the rule "never guess a year". The sparse product input ("Mug, $9") also gets invented facts ("microwave safe"). For production I would use `temperature=0` and a code-side validator.
4. **A definition was too broad.** The sentiment v3 prompt classified *"It's fine… would probably buy again"* as neutral 5/5. Sharpening the label definitions and adding a lukewarm example fixed it (5/5 positive).

## 6. Reusable rule for my next lab

**Check consistency, format validity (parsed the way production code will parse it) and accuracy against an expected answer, over at least 15 runs. Change one variable per version. Make sure the few-shot examples follow every rule in the instructions, because the model copies examples before it follows instructions.**
