# Lab Proof | Prompt Engineering Lab

## 1. CFU Summary (Reviewer Quick Check)
- **Lab Goal & Changed Artifact:** Diagnose inconsistent zero-shot prompts (`sentiment_prompt_v1`, `product_prompt_v1`, `extraction_prompt_v1`) in `prompt_engineering_lab.ipynb` for TechFlow Solutions and iteratively improve them toward >80% consistency.
- **Input & Evidence:** Executed all three v1 prompts across 5x, 10x, and 15x test batches (90 total API calls using `gpt-4o-mini`, `temperature=0.7`), recorded every single run in a `pandas` DataFrame, classified failure modes, and exported the complete raw dataset to [`results_v1.csv`](./results_v1.csv).
- **Current / Final Output (v1 Baseline — 15x Runs):**
  - **Task 1 (`sentiment_prompt_v1`):** `40.0%` top consistency (6/15 identical outputs, 7 unique variants).
  - **Task 2 (`product_prompt_v1`):** `6.7%` top consistency (1/15 identical outputs, 15 unique variants).
  - **Task 3 (`extraction_prompt_v1`):** `13.3%` top consistency (2/15 identical outputs, 13 unique variants).
- **Failure / Limitation:** Unconstrained zero-shot prompts produce extra conversational filler, multiple competing sentiment labels, fabricated product specs (`2400 DPI`, `USB receiver`), and shifting extraction field names (`Issue` vs. `Packaging Condition`), making them unreliable for automated pipelines.
- **Reusable Rule for Next Lab:** Log every run in a structured DataFrame (`task`, `version`, `run`, `input`, `output`, `failure`) saved to CSV, and change only one constraint per prompt iteration so the impact on consistency is clearly measurable.

## 2. Environment & Helper Functions (`prompt_engineering_lab.ipynb`)
### Setup
```python
import os
from openai import OpenAI
import json
from collections import Counter
import time
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
MODEL = "gpt-4o-mini"
```

### Helper Function
```python
def call_openai(prompt, system_message="You are a helpful assistant.", temperature=0.7, max_tokens=None, seed=None):
    """Helper function to call OpenAI API with specified parameters"""
    try:
        params = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ],
            "temperature": temperature
        }
        if max_tokens:
            params["max_tokens"] = max_tokens
        if seed is not None:
            params["seed"] = seed

        response = client.chat.completions.create(**params)
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

def display_response(title, response, params=None):
    """Display a response with formatting"""
    print(f"\n{'='*60}")
    print(f"📝 {title}")
    if params:
        print(f"Parameters: {params}")
    print(f"{'='*60}")
    print(response)
    print(f"{'='*60}\n")

def count_tokens_approx(text):
    """Approximate token count (roughly 4 characters per token)"""
    return len(text) // 4
```

### Part 1: Initial Zero-Shot Prompts (v1)
- sentiment_prompt_v1: "Classify this customer message: \"I love this product! It's exactly what I needed.\""
- product_prompt_v1: "Create a product description for a wireless mouse that costs $29.99."
- extraction_prompt_v1: "Extract information from this customer feedback: \"I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged.\""

### Part 2: Systematic Testing & Failure Analysis (Steps 3, 4 & 5)
All 90 runs (5x, 10x, and 15x batches across all 3 tasks) were stored in a pandas DataFrame (df_v1) with columns task, version, batch, run, input, output, and failure, and saved to `results_v1.csv`.

- 5x Runs Observation
  - Format consistency: Very low across all three tasks. Task 1 returned full sentences with varying punctuation (**...** vs. "..."), Task 2 generated multi-section marketing copy, and Task 3 mixed introductory sentences with bulleted lists.
  - Content consistency:
    - Task 1 (20.0%, 5/5 unique): Every run phrased the classification differently and paired two labels ("Positive Feedback" or "Customer Satisfaction").
    - Task 2 (20.0%, 5/5 unique): Every run generated completely different copy and invented technical specifications not present in the prompt.
    - Task 3 (60.0%, 3/5 unique): Core facts were captured, but field names (Issue vs. Packaging Condition) and order ID formatting (#12345: vs. 12345) varied.
- 10x Runs Comparison vs. 5x Runs
  - Task 1 (40.0%, 5/10 unique): Top phrasing (The customer message can be classified as "Positive Feedback" or "Satisfaction.") appeared 4/10 times, while casing and quote/bold variations persisted.
  - Task 2 (10.0%, 10/10 unique): Consistency dropped from 20.0% to 10.0%; all 10 descriptions were unique with hallucinated features.
  - Task 3 (30.0%, 6/10 unique): Consistency halved from 60.0% to 30.0%, confirming that increasing runs exposes more field-name and punctuation drift.
- 15x Runs
  - Task 1 — Sentiment Analysis (sentiment_prompt_v1):
    - Conversational filler: Outputs full sentences ("The customer message can be classified as..." / "This customer message can be classified as...") instead of a single machine-readable label.
    - Dual / drifting labels: Combines two labels (Positive Feedback or Customer Satisfaction, Satisfaction, a positive review) instead of choosing one fixed category (positive, negative, neutral).
    - Formatting & casing drift: Alternates unpredictably between **bold**, "quotes", plain text, Title Case, and lowercase across 7 unique variants in 15 runs.
  - Task 2 — Product Description Generation (product_prompt_v1):
    - Hallucinated specifications: Invents unverified hardware specs (2400 DPI, USB receiver, 33 range, battery claims) from a prompt that only provided "wireless mouse" and "$29.99".
    - Unbounded length & structure: Produces multi-paragraph marketing templates with varying headers and bullet points (0% repeat rate across 15 runs).
  - Task 3 — Data Extraction (extraction_prompt_v1):
    - Schema / key drift: Renames keys across runs (Issue: Damaged packaging vs. Packaging Condition: Damaged).
    - Value & punctuation inconsistency: Formats order numbers inconsistently (#12345: vs. 12345) and prepends conversational intro text (Here is the extracted information...), breaking automated parsing.

### Part 3: Prompt Iteration 1 (`v2` — Steps 6, 7 & 8)

Sentiment Analysis (`sentiment_prompt_v2` / `task1_v2_15x`)
- **Changes made:** Required a single lowercase label (`positive`, `negative`, or `neutral`) with no punctuation or extra text.
- **15x Result:** `100.0%` consistency (`1` unique output: `{'positive': 15}`), up from `40.0%` in `v1`.

Product Description (`product_prompt_v2` / `task2_v2_15x`)
- **Changes made:** Enforced a 2-sentence single-paragraph structure, max. 35 words, factual tone, and a ban on invented specs (such as DPI, battery life, or connectivity).
- **15x Result:** `6.7%` exact-string consistency (`15` unique outputs), matching expected creative phrasing variation while keeping length compact (`25–33` words in sample runs) and avoiding unprompted technical specs.

Data Extraction (`extraction_prompt_v2` / `task3_v2_15x`)
- **Changes made:** Requested a JSON object with fixed keys (`item_id`, `order_date`, `delivery`, `packaging`), concise values, and no outside commentary.
- **15x Result:** `73.3%` exact consistency (`2` unique outputs, up from `13.3%` in `v1`) and `11/15` valid JSON outputs via `json.loads()`.

v1 vs. v2 Comparison (15x Runs)
| Task | `v1` Consistency | `v2` Consistency | Key Takeaway |
| :--- | :---: | :---: | :--- |
| Sentiment (`task1`) | `40.0%` | `100.0%` | Strict single-word constraint eliminated filler and label drift |
| Product Description (`task2`) | `6.7%` | `6.7%` | Exact wording still varies, but length and structure stay bounded |
| Data Extraction (`task3`) | `13.3%` | `73.3%` | Schema stabilized (`2` variants), though `4/15` outputs still failed raw `json.loads()` |

### Part 4: Prompt Iteration 2 (`v3` — Few-Shot & CoT, Steps 9–11)

Few-Shot Sentiment Analysis (`sentiment_prompt_v3` / `task1_v3_15x`)
- **Technique:** Added 3 labeled few-shot examples (`positive`, `negative`, `neutral`) alongside the single lowercase word constraint.
- **15x Result:** `100.0%` consistency (`1` unique output: `{'positive': 15}`).

Chain-of-Thought Data Extraction (`extraction_prompt_v3` / `task3_v3_15x`)
- **Technique:** Added step-by-step reasoning (`Think step-by-step...`) to map facts to `item_id`, `order_date`, `delivery`, and `packaging`, outputting raw JSON without markdown fences.
- **15x Result:** `100.0%` exact consistency (`1` unique output) and `15/15` valid JSON outputs.

Few-Shot + Structure Product Description (`product_prompt_v3` / `task2_v3_15x`)
- **Technique:** Combined a 2-sentence structural specification and a 30-word / no-invented-specs constraint with a concrete input-output example.
- **15x Result:** `26.7%` exact-string consistency (`10` unique outputs, average length `18.1` words), with concise 2-sentence formatting and minor phrasing/connectivity variation in sample runs.

Overall Progression (`v1` vs. `v2` vs. `v3`, 15x Runs)
| Task | `v1` Consistency | `v2` Consistency | `v3` Consistency | Key Takeaway |
| :--- | :---: | :---: | :---: | :--- |
| Sentiment (`task1`) | `40.0%` | `100.0%` | `100.0%` | Strict format rules + few-shot examples locked in single-label output |
| Data Extraction (`task3`) | `13.3%` | `73.3%` (`11/15` JSON) | `100.0%` (`15/15` JSON) | CoT mapping + no-fences rule resolved all JSON parsing and schema drift |
| Product Description (`task2`) | `6.7%` | `6.7%` | `26.7%` (`18.1` avg words) | Structure & few-shot tightened length and layout while allowing mild lexical variety |

### Part 5: Tuning for Different Tasks (Steps 12–13)

Task Variations (`v3` Generalization Check)
- **Sentiment (`task1` variations):** Tested unseen negative, neutral, and positive customer messages; all 3 returned the expected lowercase single-word labels (`negative`, `neutral`, `positive`).
- **Product Description (`task2` variations):** Tested `mechanical keyboard` (`$79.99`, 17 words) and `portable coffee mug` (`$24.50`, 20 words); structure and length stayed concise, though phrasing like `"tactile typing experience"` shows minor stylistic leeway that can be tightened further.
- **Data Extraction (`task3` variations):** Tested two new feedback examples (`item #67890` and `item #54321`); both produced valid JSON (`Valid JSON: True`) with exact target keys (`item_id`, `order_date`, `delivery`, `packaging`) and accurate field values.

Final Evaluation & Comparison (`v1` vs. `v2` vs. `v3`, 15x Runs)
Exported comparison metrics to `final_comparison_v1_v2_v3.csv`:

| Task | `v1` Consistency | `v2` Consistency | `v3` Consistency | `v3` Unique | `v3` JSON Valid | `v3` Avg Words | Improvement (`v1` → `v3`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `task1_sentiment` | `40.0%` | `100.0%` | `100.0%` | `1` | `-` | `1.0` | `+60.0` pp |
| `task2_product_desc` | `6.7%` | `6.7%` | `26.7%` | `10` | `-` | `18.5` | `+20.0` pp |
| `task3_data_extraction` | `13.3%` | `73.3%` | `100.0%` | `1` | `15/15` | `11.0` | `+86.7` pp |

Key Takeaways
- **Strict constraints (`v2`)** immediately eliminated verbosity and label drift in sentiment (`100.0%`) and stabilized extraction schema (`73.3%`, `11/15` valid JSON)[cite: 2, 4, 8].
- **Few-shot examples + Chain-of-Thought (`v3`)** pushed extraction to `100.0%` consistency and `15/15` valid JSON, while tightening product descriptions to an average of `18.5` words.