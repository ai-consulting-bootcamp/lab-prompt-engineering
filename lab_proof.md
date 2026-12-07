# Lab Proof – Prompt Engineering Lab (M2.01)

## 1. Goal and artifact changed
- **Goal:** reach at least 80% consistency (12 of 15 identical runs) for three tasks: sentiment analysis, product description generation and data extraction from customer feedback.
- **Artifact:** [`prompt_engineering_lab.ipynb`](prompt_engineering_lab.ipynb), which holds the baseline (v1), iteration 1 (v2), iteration 2 (v3) and final prompts, plus the failure analysis and the comparison report.
- **Model:** `gpt-4o-mini`. The key is loaded from `.env`, which is git-ignored.

## 2. One input / run and its evidence
- **Input:** the review "The battery lasts all day, but the screen scratches way too easily."
- **v1 (zero-shot, temp 0.7, 15 runs):** 14 unique answers, 13% consistency. It answered with paragraphs like "The sentiment of the review is mixed…"
- **v2 ("one word: positive, negative or neutral"):** 3 unique answers, 60%. It flipped between negative and neutral.
- **v3 (3 few-shot examples + rule "good AND bad = neutral"):** 1 unique answer, 100% ("neutral").

## 3. Final output (15 runs each)

| Task | v1 | v2 | v3 | Final (temp 0) |
|---|---|---|---|---|
| Sentiment | 13% | 60% | 100% | **100%** |
| Product description | 7% | 13% | 53% | **100%** |
| Extraction | 7% | 87% | 27% | **100%** |

The Step 12 variations covered 7 new inputs at 5 runs each: six scored 100% and one scored 80%, and every answer was correct.

## 4. Failure / limitation
- Chain of thought made extraction **less** consistent (87% → 27%) because the model rephrased the values while reasoning.
- The final "shortest exact words" rule made extraction 100% consistent but lost information: the issue became "broken" and dropped "support never replied".
- Temperature 0 is not fully deterministic: the running-shoes product scored 80%, not 100%.

## 5. Reusable rule
Lock the output format first (labels, JSON keys, a template), add few-shot examples second, and lower the temperature last. Use chain of thought for reasoning tasks, not for copying facts.
