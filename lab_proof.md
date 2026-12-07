# Lab Proof: Prompt Engineering Lab (TechFlow Solutions)

## Entry Point & Linked Artifacts
- Notebook with all code and outputs: [lab_prompt-egineering_SalvatoreGargiulo.ipynb](./lab_prompt-egineering_SalvatoreGargiulo.ipynb)
- Lab instructions: [instructions.md](./instructions.md)
- Raw 15-run outputs, v1 prompts: [15-runs_v1.txt](./15-runs_v1.txt)
- Raw 15-run outputs, v2 prompts: [prompt-answers-v2.txt](./prompt-answers-v2.txt)
- Raw 15-run outputs, v3 prompts: [Prompt-answers-v3.txt](./Prompt-answers-v3.txt)

## Lab Goal & Artifact Changed
Goal: make three customer-service chatbot prompts (sentiment analysis, product description, data extraction) reliable by testing each one repeatedly, finding failure patterns and improving them.
Artifact changed: the prompts in the notebook, from `*_prompt_v1` (zero-shot) to `*_prompt_v2` (structure and constraints) to `*_prompt_v3` (few-shot and Chain-of-Thought). The helper `call_openai` uses `temperature=0`, `seed=42` and no token limit.

## Run & Query Details

### Input
- Sentiment: "I love this product! It's exactly what I needed."
- Product: "Create a product description for a wireless mouse that costs $29.99."
- Extraction: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."
- Each prompt was run 5, 10 and 15 times. Consistency = % of runs identical to the most common response (target: above 80%).

### Evidence Produced

| Task | v1 unique | v1 consistency | v3 unique | v3 consistency |
|---|---|---|---|---|
| Sentiment analysis | 4 | 60% | 1 | 100% |
| Product description | 7 | 26.7% | 3 | 53.3% |
| Data extraction | 1 | 100% (text, not JSON) | 1 | 100% (15/15 valid JSON) |

Failure patterns found in v1:
- **Sentiment:** no clean label. The model answered "Positive Feedback or Customer Satisfaction", with changing wording and capitalisation.
- **Product description:** invented specs in every run ("2.4GHz", "33 feet", "12 months of battery life"), contradictory claims ("battery (included)" in some runs only) and about 300 words per answer.
- **Extraction:** the output was markdown text with a filler sentence, not JSON.
- **More runs:** 5, 10 and 15 runs confirmed the same failures and exposed rarer wording variations.

Fixes applied:
- **v2:** fixed labels and a one-word answer, a fixed structure with a 60-80 word limit, and a JSON schema with named fields.
- **v3:** two few-shot examples (sentiment, product) and a Chain-of-Thought instruction (extraction).

### Final Output
- Sentiment v3 returns `positive` in 15 of 15 runs (100%).
- Product v3 follows the same structure in all 15 runs: a 5-word headline, a 2-sentence description, 3 bullets and one call to action. Length is 60-62 words, with no battery, range or compatibility claims. Consistency is 53.3%, with 3 versions that differ by only 1-2 words.
- Extraction v3 returns the same valid JSON in 15 of 15 runs: `order_id`, `order_date`, `delivery_sentiment`, `packaging_sentiment`, `issues`.
- Step 12 variations (negative, neutral and mixed messages): [add your results here: messages tested and the label counts].

## Failure or Limitation Hit
- **Limitation:** product description reached only 53.3% exact-match consistency, below the 80% target. Exact match is a strict measure for creative text, because the remaining differences are one or two words in an otherwise identical format.
- **Limitation:** the sentiment and extraction prompts were each tested on one main input. Their 100% results do not prove they work on other messages. Step 12 was meant to test this.
- **Failure during testing:** an early variation test returned `neutral` for every message because the message was not inserted into the prompt. Printing the prompt before sending it showed the problem.

## Reusable Rule for the Next Lab
Run each prompt at least 15 times and judge both consistency and usability. A prompt can be 100% consistent and still produce an unusable format. Print the final prompt before every test.