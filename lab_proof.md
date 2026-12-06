# TechFlow Solutions — Prompt Engineering Lab Proof

## 1. Lab goal

The goal of this lab was to diagnose inconsistent chatbot prompts for TechFlow Solutions and improve three tasks:

1. Sentiment analysis: classify customer messages as positive, negative or neutral.
2. Product description generation: create product descriptions from basic product information.
3. Data extraction: extract structured information from unstructured customer feedback.

The work followed the assignment's iterative process: establish a zero-shot baseline, run repeated tests, document failure patterns, improve prompts, apply task-specific techniques, and test task variations.

## 2. Environment and workflow

- Language: Python
- Editor: Visual Studio Code
- API: OpenAI Python SDK, using the Responses API
- Model used: `gpt-5.6-luna`
- Reasoning effort: `medium`
- API key: loaded locally from an environment file using `python-dotenv`; the key is not included in the submission.
- Main command used in PowerShell: `python prompt_engineering_lab.py`

The experiments were run sequentially. Results were saved as JSON evidence files. Repeated-run tests used 5, 10 or 15 calls per task as described below.

## 3. Baseline diagnosis — Version 1

The same original prompts and inputs were tested repeatedly.

| Task | Baseline result | Main finding |
|---|---:|---|
| Sentiment analysis | 5/5, 10/10 and 15/15 returned `positive` | Consistent on the one clearly positive example, but this did not test negative, neutral or mixed messages. |
| Product description | 5-, 10- and 15-run outputs were relevant | Structure, wording and length varied. Some outputs added details or claims not explicitly supplied. |
| Data extraction | 7/15 used the dominant exact schema; 8/15 differed | Key names and value types varied, making downstream processing less reliable. |

### Main failure patterns

- **Sentiment:** the original positive-only test was too narrow to establish performance across sentiment categories.
- **Product descriptions:** output formatting and length varied, and some runs introduced unsupported details.
- **Data extraction:** semantically similar information was returned under inconsistent key names and sometimes different data types.

The detailed baseline analysis is in `failure_analysis.md`. Raw repeated-run evidence is in `baseline_5_runs.json`, `baseline_10_runs.json` and `baseline_15_runs.json`.

## 4. Prompt improvements

### Sentiment analysis

**Version 2:** clarified the definitions of positive, negative and neutral, and required one lowercase label with no explanation.

- Test input: clearly positive customer feedback.
- Result: 15/15 returned `positive` with the required format.
- Limitation: this was still only one clearly positive input.

**Version 3:** added few-shot examples for positive, negative and neutral messages, and clarified how to classify mixed feedback.

- Test input: mixed feedback about excellent sound quality, a failed earbud and unanswered customer support.
- Expected overall classification: `negative`.
- Result: 15/15 returned `negative`; format and classification checks passed in all 15 runs.

### Product description generation

**Version 2:** added a title, one paragraph, exactly three bullet points, an 80–100-word target, professional tone and instructions not to invent product details.

- Result: all 15 runs produced a title and exactly three bullet points.
- 12/15 met the 80–100-word range.
- Some outputs still included wording or claims that were more specific than the supplied facts.

**Version 3:** added few-shot examples, retained the required structure and word range, reinforced factual limits, and instructed the model to check the output before returning it.

- Test input: an urban commuter backpack with specified material, capacity and features.
- Result: 15/15 outputs met the 80–100-word check and contained exactly three bullet points.
- Limitation: a later task-variation test produced a 79-word description, one word below the minimum. This shows that the word-count constraint was not fully reliable on a different product input.

### Data extraction

**Version 2:** specified seven exact JSON keys, required all values to be strings, and instructed the model to use empty strings when information was missing.

- Result: 15/15 retained the exact seven keys and string value types.
- 13/15 matched the dominant wording across all seven fields.

**Version 3:** added an internal step-by-step review and verification instruction while retaining the fixed JSON schema. The prompt asked the model not to reveal its internal reasoning.

- Test input: feedback about TechFlow X200 headphones, including a product issue and a support interaction.
- Result: 15/15 returned valid JSON with the exact keys and order and string values. Each of the seven fields had 15/15 identical values across the runs.
- Token usage recorded for this 15-run experiment: 6,345 input tokens, 1,245 output tokens, 7,590 total tokens.

## 5. Task variation tests — Step 12

The best Version 3 prompts were tested on one new input per task. Three API calls were made in total.

| Task | Variation | Result |
|---|---|---|
| Sentiment | Clearly negative feedback about sound interruptions, short battery life and unanswered support emails | Pass: returned `negative`. |
| Product description | Insulated Lunch Bag for office workers | Partial pass: title, paragraph and three bullets were present, but the output was 79 words, below the 80-word minimum. |
| Data extraction | Feedback with product name, positive comment and issue, but no purchase date, support interaction or requested resolution | Pass: extracted stated facts and left unavailable fields empty. |

The variation test used 1,527 tokens in total: 929 input tokens and 598 output tokens.

Evidence: `task_variations_results.json`.

## 6. Overall comparison

| Task | Baseline finding | Final Version 3 repeated-run result | Variation result |
|---|---|---|---|
| Sentiment | 15/15 positive on one positive input; limited coverage | 15/15 negative on the mixed-feedback test input | Correctly classified a separate negative input |
| Product description | Variable structure and unsupported additions | 15/15 met the tested word-count and three-bullet checks | Structure passed, but word count was 79 |
| Data extraction | 7/15 used the dominant exact schema | 15/15 valid schema, correct key order and string values; 100% field-level consistency | Missing information correctly represented by empty strings |

These results measure consistency and format compliance on the inputs tested. They do not establish general accuracy across every possible customer message or product.

## 7. Conclusion

The experiments showed that prompt improvements should be matched to the task:

- For **classification**, explicit category definitions, examples and a strict one-label output helped produce consistent results.
- For **generation**, examples and structural constraints improved the consistency of the product descriptions, although a new input exposed a remaining word-count weakness.
- For **extraction**, a fixed schema, explicit field definitions, empty-string rules and an internal verification instruction produced highly consistent structured output.

The strongest measured improvement was in data extraction: the baseline used the dominant exact schema in 7/15 runs, while Version 3 returned the exact schema and consistent field values in 15/15 runs.

A key limitation is that each task variation was tested once. The repeated-run results therefore demonstrate consistency on their specific test inputs, not broad generalisation. Further testing with a wider range of positive, negative, neutral and mixed messages, different product categories, and varied feedback structures would be needed before production deployment.

## 8. Reusable prompt engineering rule

**Define the expected output precisely, give examples where useful, constrain unsupported content, and test the prompt repeatedly on both the same input and new variations. Measure format compliance separately from factual accuracy and overall quality.**

## 9. Evidence files

Keep the following files in the same folder as this document and retain the filenames so the evidence references remain valid:

- `prompt_engineering_lab.py` — Python script used for the task-variation tests (Step 12).
- `failure_analysis.md` — baseline failure analysis.
- `baseline_5_runs.json` — baseline 5-run evidence.
- `baseline_10_runs.json` — baseline 10-run evidence.
- `baseline_15_runs.json` — baseline 15-run evidence.
- `sentiment_v2_test.json` — single Version 2 sentiment test.
- `sentiment_v2_15_runs.json` — Version 2 sentiment repeated-run evidence.
- `sentiment_v3_test.json` — single Version 3 sentiment test.
- `sentiment_v3_15_runs.json` — Version 3 sentiment repeated-run evidence.
- `product_v2_test.json` — single Version 2 product-description test.
- `product_v2_15_runs.json` — Version 2 product-description repeated-run evidence.
- `product_v3_15_runs.json` — Version 3 product-description repeated-run evidence.
- `extraction_v2_test.json` — single Version 2 extraction test.
- `extraction_v2_15_runs.json` — Version 2 extraction repeated-run evidence.
- `extraction_v3_test.json` — single Version 3 extraction test.
- `extraction_v3_15_runs.json` — Version 3 extraction repeated-run evidence.
- `task_variations_results.json` — Step 12 variation-test evidence.

**Submission check:** confirm that every listed file is present in the submission folder. If a file is missing, remove its entry or restore the file before submitting. The current `prompt_engineering_lab.py` is the Step 12 variation-test script; include any earlier prompt/code versions separately if your instructor expects the full historical workflow code.

## 10. Cost and usage note

Token usage was captured for the Version 3 extraction repeated-run experiment and the Step 12 variation tests. Earlier experiments did not consistently save usage metadata, so a complete historical token total or exact monetary cost cannot be calculated from the available records.
