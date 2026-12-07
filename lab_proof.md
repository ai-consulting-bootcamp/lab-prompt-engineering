# Lab Proof: Prompt Engineering Lab

**Notebook:** [`prompt_engineering_lab.ipynb`](./prompt_engineering_lab.ipynb)
**Screenshots:** [`images/`](./images/)
**Model:** `gpt-4o-mini` · **Temperature:** 0.7 for every test, so versions are compared fairly.

---

## 1. Lab goal and the artifact I changed

**Goal:** Fix TechFlow's unreliable chatbot prompts for three tasks:
- sentiment analysis (classification)
- product description (generation)
- data extraction (analysis)

The method was to run each prompt many times, find failure patterns, and improve the prompts until they were consistent.

**Artifact:** The prompts in `prompt_engineering_lab.ipynb`. Each task went through these versions:

| Task | v1 (baseline) | v2 (structure + constraints) | v3 (advanced technique) |
|---|---|---|---|
| Sentiment | `sentiment_prompt_v1` | `sentiment_prompt_v2`: fixed label list, one-label rule | `sentiment_prompt_v3`: few-shot examples |
| Product | `product_prompt_v1` | `product_prompt_v2_geo`: facts only, fixed structure, 90–130 words, GEO format | `product_prompt_v3`: few-shot example of a different product |
| Extraction | `extraction_prompt_v1` | `extraction_prompt_v2`: JSON with fixed fields | `extraction_prompt_v3`: Chain-of-Thought + JSON; `extraction_prompt_v3b`: CoT + fixed action list |

**Setup (Step 1):**
- The API key is loaded from `.env` with `python-dotenv`. `.env` is listed in `.gitignore`.
- Helper `call_openai()` makes one call.
- Helper `run_prompt_multiple_times()` runs a prompt several times in parallel with `ThreadPoolExecutor`.

---

## 2. Diagnosing failures: v1 baseline (Steps 2–5)

Each v1 prompt was run 1, 5, 10 and 15 times with the same input.

| Prompt | 5 runs | 10 runs | 15 runs |
|---|---|---|---|
| Sentiment v1 | 5/5 distinct | 8/10 distinct | 9/15 distinct |
| Product v1 | 5/5 distinct | 10/10 distinct | 15/15 distinct |
| Extraction v1 | 5/5 distinct | 6/10 distinct | 15/15 distinct |

### Failure analysis

| Prompt | Format failures | Content failures |
|---|---|---|
| Sentiment v1 | Full sentence instead of a label; `**bold**`; sometimes an explanation | Two labels joined by "or" ("Positive Feedback **or** Customer Satisfaction"); label wording changes every run |
| Product v1 | 213–350 words; bold headings, bullet lists, sales pitch | **Invented facts**: brand names ("SwiftClick", "SwiftConnect"), "33 feet" range, DPI settings, Linux support |
| Extraction v1 | Markdown bullets, not machine-readable; intro sentence ("Here is the extracted information…") | Field names change ("Delivery Speed" / "Delivery Experience" / "Delivery"; "Order Number" / "Item Number"); `#12345` vs `12345` |

**What more runs revealed:**
- With 5 runs, every prompt looked equally bad (5/5 distinct).
- With 10–15 runs, the *type* of failure became clear:
  - sentiment always meant "positive", but the wording never repeated
  - extraction mostly varied in field names
  - product varied in everything, including made-up facts

Evidence:
- v1 single runs: [01](images/01_step2_v1_sentiment_product_single_run.png), [02](images/02_step2_v1_extraction_single_run.png)
- 5 runs: [03](images/03_step3_v1_sentiment_product_5_runs.png), [04](images/04_step3_v1_extraction_5_runs.png)
- 10 runs: [05](images/05_step4_v1_sentiment_10_runs.png), [06](images/06_step4_v1_product_10_runs.png), [07](images/07_step4_v1_extraction_10_runs.png)
- 15 runs: [08](images/08_step5_v1_15_runs_code.png), [09](images/09_step5_v1_15_runs_output.png)

---

## 3. Iteration 1: v2, structure and constraints (Steps 6–8)

| Step | Change | Result |
|---|---|---|
| 6 Sentiment v2 | Allowed labels: `positive feedback`, `negative feedback`, `neutral feedback`; one label, lowercase, no explanation | **1/10 distinct**: `positive feedback` every run |
| 7 Product v2 (GEO) | Facts list ("use ONLY these"); structure: headline, spec sentence, "Best for:", 2 Q&A, price; 90–130 words; no hype, no brand | 111–127 words; **10/10** runs with the full structure; no invented facts |
| 8 Extraction v2 | JSON with 6 fixed fields and allowed values; `null` for missing info; no text outside the JSON | Valid JSON; 6/10 distinct. Only `suggested_action` (free text) varied, while the 5 fixed fields were identical in every run |

**GEO choice for the product prompt:** The description is written so AI search tools can quote it. It has a clear first sentence with specs, concrete facts, a "Best for:" line that matches buyer searches, and short Q&A lines.

Evidence:
- Sentiment v2: [10](images/10_step6_sentiment_v2_prompt.png), [11](images/11_step6_sentiment_v2_output.png)
- Product v2 (GEO): [12](images/12_step7_product_v2_geo_prompt.png), [13](images/13_step7_product_v2_geo_output.png)
- Extraction v2: [14](images/14_step8_extraction_v2_prompt.png), [15](images/15_step8_extraction_v2_output.png)

---

## 4. Iteration 2: v3, few-shot and Chain-of-Thought (Steps 9–11)

| Step | Technique | Result (15 runs) |
|---|---|---|
| 9 Sentiment v3 | Few-shot: 2 labelled examples, prompt ends with `Label:` | **1/15 distinct** (`positive feedback`), 100% |
| 10 Extraction v3 | Chain-of-Thought: 6 reasoning steps under `Reasoning:`, then `JSON:` | **15/15 valid JSON**, but 10/15 distinct JSON results |
| 11 Product v3 | Few-shot: one full example description (wireless keyboard), then the mouse facts | 70–111 words; **14/15** within 90–130 words; **14/15** with the full structure |

Evidence:
- Sentiment v3: [16](images/16_step9_sentiment_v3_fewshot_prompt.png), [17](images/17_step9_sentiment_v3_output.png)
- Extraction v3: [18](images/18_step10_extraction_v3_cot_prompt_and_code.png), [19](images/19_step10_extraction_v3_cot_output.png)
- Product v3: [20](images/20_step11_product_v3_fewshot_prompt.png), [21](images/21_step11_product_v3_output.png)

### Fixing extraction v3 → v3b

Chain-of-Thought alone did **not** make extraction consistent. I found two causes:

1. `suggested_action` was still free text ("Apologize and offer a refund.", "Review packaging standards", …).
2. The comparison used raw text, so spacing or field-order differences counted as different answers.

**Changes:**
- **Prompt (v3b):** step 6 now chooses from a fixed list: `send_replacement`, `issue_refund`, `apologize_and_log`, `track_shipment`, `no_action`.
- **Measurement:** a `clean_json()` helper takes the part after `JSON:`, removes code fences, and normalises the JSON with `json.dumps(..., sort_keys=True)`. Runs are now compared on data, not text.

| Version | Valid JSON | Distinct results | Consistency |
|---|---|---|---|
| v3 CoT | 15/15 | 8/15 | 40% |
| v3b CoT + fixed actions | 15/15 | 2/15 | **80%** |

Evidence: [24](images/24_extraction_fix_v3_vs_v3b.png)

---

## 5. Task variations (Step 12)

Product v3 was tested on **two new products** to check that it works beyond the mouse.

The keyboard example was kept. Only the facts block was replaced by a `{facts}` slot.

| New product | Word range | Within 90–130 words | Full structure |
|---|---|---|---|
| USB-C charger, $19.99 | 89–113 | 14/15 | 14/15 |
| Noise-cancelling headphones, $89.99 | 95–110 | 15/15 | 15/15 |

The descriptions used the new facts and the correct price. No keyboard wording was copied.

Evidence: [22](images/22_step12_product_variations_code.png), [23](images/23_step12_product_variations_output.png)

---

## 6. Final evaluation: v1 vs v3 (Step 13)

**Run:** each prompt 15 times, temperature 0.7, in one cell (`final_results` DataFrame).

**Consistency** = % of runs that gave the most common answer:
- Extraction compares the JSON part only.
- Product counts runs that follow the required structure (the text is always different).

| Task | Version | Distinct answers | Consistency | Extra check |
|---|---|---|---|---|
| Sentiment | v1 | 12/15 | 20% | Long sentences, two labels |
| Sentiment | v3 few-shot | 1/15 | **100%** | `positive feedback` |
| Extraction | v1 | 13/15 | 20% | Valid JSON 0/15 |
| Extraction | v3b CoT + fixed actions | 2/15 | **87%** | Valid JSON 15/15 |
| Product | v1 | 15/15 | 0% | 266–350 words |
| Product | v3 few-shot | 15/15 | **80%** | 66–119 words |

**This is the run, its input and its evidence.**
- Input for each task: the same v1 message, product and feedback used throughout.
- Code: [25](images/25_step13_final_comparison_code.png), [27](images/27_step13_final_comparison_code_v3b.png)
- First run, with extraction v3 at 13%: [26](images/26_step13_final_comparison_run1_v3.png)
- Final run, with extraction v3b at 87%: [28](images/28_step13_final_comparison_run2_v3b.png)
- Summary table and v3b prompt: [29](images/29_step13_summary_table_and_v3b_prompt.png)

### Final output

| Task | v1 → final consistency | Technique that helped most |
|---|---|---|
| Sentiment | 20% → **100%** | Fixed label list + few-shot examples |
| Extraction | 20% → **87%** | JSON format + Chain-of-Thought + fixed action list |
| Product | 0% → **80%** | Facts list + fixed structure + few-shot example |

**Conclusion:**
- Sentiment and extraction are now above the 80% target.
- Product is at the target in the final run (80%) and above it in Step 11 and Step 12 (14/15 = 93%, 15/15 = 100%).
- The biggest gain for every task came from **constraining the output**: fixed labels, fixed JSON fields with allowed values, and a fixed structure.
- Few-shot and Chain-of-Thought helped most once the output was already constrained.

---

## 7. Failures and limitations

- **Chain-of-Thought did not improve consistency on its own.** Extraction v3 scored 13% in the first Step 13 run and 40% in the side-by-side test. Free-text fields kept varying until they were restricted to a fixed list (v3b).
- **The sentiment v3 test is too easy.**
  - Both few-shot examples are positive.
  - In the final run the test message was overwritten with the second example's text, so the model classified a message it had already seen.
  - The 100% shows format consistency, not that the prompt generalises to negative or neutral messages.
  - Next check: test v3 on new negative, neutral and mixed messages.
- **Product consistency measures format, not quality.** The structure check only looks for `Best for:`, `Q:`, `A:` and `Price:`. Word count uses `split()`, so it is approximate.
- **Results vary between runs at temperature 0.7.** For example, sentiment v1 was 9/15 distinct in Step 5 and 12/15 in Step 13. Numbers are from single 15-run samples.

---

## 8. Reusable rule for the next lab

> **Constrain the output before adding clever techniques.** Give the model a fixed set of allowed values (labels, JSON fields, action codes, a structure template). Measure consistency on the *parsed* result, not the raw text, and run at least 15 times before trusting a number.
