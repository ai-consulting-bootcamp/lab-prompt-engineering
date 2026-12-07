# Lab Proof: Prompt Engineering Lab (TechFlow chatbot prompts)

## 1. Lab goal and artifact

**Goal:** Take three weak zero-shot prompts (sentiment analysis, product description, data extraction), measure how unreliable they are by running each one many times, and improve them step by step with clearer instructions (v2), then few-shot and Chain-of-Thought (v3). Target: above 80% consistency over 15 runs.

**Artifact I changed:** `prompt_engineering_lab.ipynb` (all code and prompts).

**Supporting files (next to this file):**
- `outputs/v1_results.json`: raw outputs of the v1 prompts (5, 10, 15 runs)
- `outputs/all_results.json`: all runs for v1, v2, v3 and the variation test
- `outputs/final_comparison.md`: the final comparison table

**Setup:** model `gpt-4o` (from `.env`), temperature 1.0 for every experiment, so only the prompt changes. Each prompt was run 15 times at once with a thread pool.

**How I measured consistency (same checkers for every version):**
- `valid %`: share of runs that follow the format rules. Sentiment: exactly one of positive/negative/neutral. Description: headline plus exactly 3 bullets, at most 80 words, mentions the price. Extraction: raw JSON (no code fences) with exactly the 4 required keys and the right order number (a `reasoning` key is allowed).
- `unique`: number of different responses in 15 runs. Lower means more stable.

## 2. Input and evidence

**Inputs (15 runs each):**
- Sentiment: "I love this product! It's exactly what I needed."
- Description: wireless mouse, $29.99
- Extraction: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."

**v1 failure analysis (15 runs, zero-shot prompts from the lab):**
```
sentiment_v1     runs=15  valid=  0.0%  unique= 8  most-common=26.7%
description_v1   runs=15  valid=  0.0%  unique=15  most-common=6.7%
extraction_v1    runs=15  valid=  0.0%  unique=15  most-common=6.7%
```

| Prompt | valid % | unique | Failure pattern (real examples) |
|---|---|---|---|
| sentiment_v1 | 0 | 8 | Full sentences, not one label: "This customer message can be classified as positive feedback or a positive review." Many different wordings. |
| description_v1 | 0 | 15 | Different length, structure, and product name every time ("SwiftClick", "SleekGlide"...); markdown headings and bold; several cut off mid-sentence (see limitations). |
| extraction_v1 | 0 | 15 | Prose or bullet lists with different labels each run, e.g. "The customer ordered item #12345 on March 15th. They noted that the delivery was fast, but the packaging was damaged." No JSON at all. |

**v2: clearer instructions, strict format, no examples (15 runs):**
```
sentiment_v2     valid=100.0%  unique= 1
description_v2   valid=100.0%  unique=15
extraction_v2    valid=100.0%  unique= 4
```

**v3: few-shot (sentiment, description) and Chain-of-Thought (extraction), 15 fresh runs:**
```
sentiment_v3     valid=100.0%  unique= 1  (all 15 outputs: "positive")
description_v3   valid=100.0%  unique=15
extraction_v3    valid=100.0%  unique=15  (each "reasoning" text differs)
```

**Variation test (new inputs, 5 runs per input, same test set for v1 and v3):**
- Sentiment: 6 messages (including sarcasm: "Great, another late delivery. Just what I needed.", and neutral facts).
- Description: 3 products (keyboard, water bottle, laptop stand) with different prices.
- Extraction: 3 feedback texts (order number without `#`; no date and no clear packaging comment).

```
sentiment_v1     calls=30  valid=  0.0%  correct= 36.7%
sentiment_v3     calls=30  valid=100.0%  correct=100.0%
description_v1   calls=15  valid=  0.0%  correct=  0.0%
description_v3   calls=15  valid=100.0%  correct=100.0%
extraction_v1    calls=15  valid=  0.0%  correct=  0.0%
extraction_v3    calls=15  valid=100.0%  correct=100.0%
```

## 3. Final output

Final comparison on the original inputs (v3 re-run 15 times, `outputs/final_comparison.md`):

| Task | v1 valid % | v2 valid % | v3 valid % | v1 unique | v3 unique | Improvement (v3 - v1) |
|---|---|---|---|---|---|---|
| sentiment | 0.0 | 100.0 | 100.0 | 8 | 1 | +100.0 points |
| description | 0.0 | 100.0 | 100.0 | 15 | 15 | +100.0 points |
| extraction | 0.0 | 100.0 | 100.0 | 15 | 15 | +100.0 points |

All three final prompts meet the target (above 80% over 15 runs). They also held at 100% on the new test inputs. I did not need to re-tune any v3 prompt.

**Example v3 outputs:**

Sentiment: `positive`

Description (wireless mouse, $29.99):
```
Precision, Ergonomic Control
- Navigate with smooth, responsive tracking.
- Comfortable grip reduces hand fatigue.
- Just $29.99 for seamless performance.
```

Extraction:
```json
{
  "reasoning": "First, find the order number, which is 12345. Next, find the date, which is March 15th. Then, what is said about delivery: it was fast. Finally, what is said about packaging: it was damaged.",
  "order_number": "12345",
  "order_date": "March 15th",
  "delivery_feedback": "fast",
  "packaging_feedback": "damaged"
}
```

**Which change helped most:** v1 → v2 (clear instruction, exact format, constraints) raised all three prompts from 0% to 100% valid. v3 added no measurable gain on these inputs, because v2 was already at 100%.

## 4. Failure or limitation

- **Failure:** The v2 cell crashed with `NameError: name 'SENT_MSG' is not defined`. The cell that defines `SENT_MSG`, `PRODUCT`, and `FEEDBACK` had not been run in the current kernel session. **Fix:** I ran that cell again. After a kernel restart, `results` is empty, so I reloaded the saved v1 data from `outputs/v1_results.json` instead of re-running the API calls.
- **Limitation 1 (v1 truncation):** My helper limited answers to 300 tokens, so several v1 descriptions end mid-sentence. They would have failed the format check anyway, but the cutoff adds to the v1 failures. I did not re-run v1 with a higher limit.
- **Limitation 2 (v1 was never told the format):** The checker tests rules that the v1 prompts never asked for. The 0% to 100% jump shows the effect of adding instructions, not a better model.
- **Limitation 3 (format is not truth):** The v3 descriptions are valid but invent facts the prompt never gave, for example "Connects seamlessly via Bluetooth" and "battery goes up to 18 months without replacement". My checker cannot detect this.
- **Limitation 4 (the "unique" metric):** For free-text tasks, 15 unique responses is expected and not a failure. For extraction v3, uniqueness went up (4 in v2, 15 in v3) because each `reasoning` text differs. The extracted values also vary in wording ("fast" vs "The delivery was fast").
- **Limitation 5 (easy test input):** The 15-run sentiment input is easy (clearly positive), and v2 already scored 100%, so I could not see a benefit of few-shot there. The variation test compared v1 and v3 only, so it cannot separate the effect of v2 from v3.
- **Unanswered question:** Would few-shot or Chain-of-Thought help more on harder inputs (mixed sentiment, a missing order number), and could a rule like "use only facts given in the prompt" stop the invented product details?

## 5. Reusable rule for my next lab

Write a pass/fail checker before testing, and use the same checker on every version of the prompt. Then read the raw outputs, because a 100% format score can hide wrong or invented content.