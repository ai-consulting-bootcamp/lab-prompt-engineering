# Lab Proof – Prompt Engineering Lab (M2.01)

## 1. Goal and artifact changed
- **Goal:** reach at least 80% consistency (12 of 15 identical runs) for three tasks: sentiment analysis, product description generation and data extraction from customer feedback.
- **Artifact:** [`prompt_engineering_lab.ipynb`](prompt_engineering_lab.ipynb), with baseline (v1), iteration 1 (v2, Steps 6–8), iteration 2 (v3, Steps 9–11), a structured chain-of-thought fix for Step 10 (v4), the final prompts at temperature 0, task variations, a comparison report, and Challenges 1–4.
- **Model:** `gpt-4o-mini`. The key is loaded from `.env`, which is git-ignored. Consistency is an exact string match against the most common answer.

## 2. One input / run and its evidence
- **Input:** the review "The battery lasts all day, but the screen scratches way too easily."
- **v1 (zero-shot, temp 0.7, 15 runs):** 15 unique answers, 7%. It answered with paragraphs like "The sentiment of the review is mixed…"
- **v2 ("one word: positive, negative or neutral"):** 80% (12 neutral, 2 mixed, 1 negative).
- **v3 (3 few-shot examples + rule "good AND bad = neutral"):** 1 unique answer, 100% ("neutral").

## 3. Final output (15 runs each)

| Task | v1 | v2 | v3 | Step 10 fix (structured CoT) | Final (temp 0) |
|---|---|---|---|---|---|
| Sentiment | 7% | 80% | 100% | – | **100%** |
| Product description | 7% | 13% | 47% | – | **100%** |
| Extraction | 7% | 93% | 33% | **100%** | **100%** |

The Step 12 variations covered 7 new inputs at 5 runs each at temperature 0: all 7 scored 100% and every answer was correct.

The bonus challenges: the temperature sweep showed product consistency falling 100% → 10% from temperature 0 to 1.5, and the multi-task prompt went from 80% as one prompt to 100% as two stages (extraction, then a tagline from the structured result).

## 4. Failure / limitation
- Free-form chain of thought made extraction **less** consistent (93% → 33%), because the model paraphrased values while reasoning. Rewriting it as structured CoT (one quoted line per field) fixed it: 100% at temperature 0.7.
- The "shortest exact words" final extraction prompt is 100% consistent but loses information: the issue becomes "broken" and drops "support never replied". The structured CoT version keeps the full text.
- Temperature 0 is not fully deterministic: the single multi-task prompt still gave 3 different answers in 15 runs (80%). Splitting it into two stages fixed it (100%).

## 5. Reusable rule
Lock the output format first (labels, JSON keys, a template), add few-shot examples second, and lower the temperature last. If you use chain of thought for extraction, make every reasoning step a direct quote from the input.
