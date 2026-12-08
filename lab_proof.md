# Lab Proof: Prompt Engineering Lab (`TechFlow Solutions`)

## 1. Lab Goal & Artifact Changed
- **Goal:** Diagnose prompt inconsistency across TechFlow Solutions' customer service chatbot tasks (`Sentiment Analysis`, `Product Description Generation`, and `Data Extraction`) and iterate from naïve zero-shot prompts (`v1`) to constraint-driven (`v2`) and few-shot / Chain-of-Thought (`v3`) prompts achieving `>80%` consistency across 15 runs.
- **Artifact:** [`prompt_engineering_lab.ipynb`](./prompt_engineering_lab.ipynb)

## 2. Input, Run & Empirical Evidence (15 Iterations per Version)
All prompts were evaluated across 15 runs using `gpt-4o-mini` via `run_iterations()` in `prompt_engineering_lab.ipynb`.

| Task | Metric | `v1` (Zero-Shot Baseline) | `v2` (Format & Constraints) | `v3` (Few-Shot / CoT + Params) | Net Improvement (`v1 → v3`) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Sentiment Analysis** | Exact-Match Consistency | 26.7% (10 uniq) | 100.0% (1 uniq) | **100.0% (1 uniq)** | **+73.3 pp** |
| | Format Compliance (`positive/negative/neutral`) | 0.0% | 100.0% | **100.0%** | **+100.0 pp** |
| **Product Description** | Exact-Match Consistency | 6.7% (15 uniq) | 6.7% (15 uniq) | **46.7% (6 uniq)** | **+40.0 pp** |
| | Format Compliance (4 sections, 3 bullets, 55–85 words) | 0.0% | 100.0% | **100.0%** | **+100.0 pp** |
| **Data Extraction** | Exact-Match Consistency | 20.0% (12 uniq) | 80.0% (2 uniq) | **46.7% (8 uniq)** | **+26.7 pp** |
| | Format Compliance (Valid JSON schema) | 0.0% | 100.0% | **100.0%** | **+100.0 pp** |

## 3. Final Outputs (`v3`)
- **Sentiment Analysis (`sentiment_prompt_v3`):**
  ```text
  positive
  ```
- **Product Description (`product_prompt_v3`):**
  ```text
  Headline: Effortless Control with Wireless Freedom  
Overview: Enhance your computing experience with a sleek wireless mouse designed for comfort and precision. Priced at $29.99, this mouse offers seamless navigation without the hassle of cords.  
Highlights:  
- Comfortable Design: Ergonomic shape fits naturally in your hand for extended use.  
- Cordless Convenience: Enjoy the freedom of wireless connectivity for a clutter-free workspace.  
- Precision Tracking: Smooth and accurate tracking for all your tasks.  
CTA: Grab yours now and elevate your productivity!
  ```
- **Data Extraction (`extraction_prompt_v3` with CoT + JSON mode):**
  ```json
  {
  "reasoning": "The customer mentioned an order identifier of 12345 and a date of March 15th. The positive aspect noted is that the delivery was fast. The negative aspect is that the packaging was damaged. Follow-up action may be needed to address the damaged packaging.",
  "order_id": "12345",
  "order_date": "March 15th",
  "positive_feedback": "The delivery was fast",
  "negative_feedback": "The packaging was damaged",
  "requires_follow_up": true
}
  ```

## 4. Failure / Limitation Hit
- **Baseline & Mid-Iteration Failure:** In `v1`, `Data Extraction` had `0%` valid JSON compliance (returning Markdown bullets/prose), and even in `v2` without `response_format={"type": "json_object"}`, occasional outputs wrapped JSON in ```json markdown fences, breaking `json.loads()`.
- **Edge-Case Limitation:** During Step 12 variation testing, sarcasm in sentiment analysis (e.g., *"Oh great, another software update that wiped all my saved settings"*) and relative dates in extraction (e.g., *"since yesterday morning"*) required explicit sarcasm examples and a reference timestamp to normalize reliably.

## 5. Reusable Rule for Future Labs
- Separate **format compliance** (automated schema/structure validation) from **exact-match consistency**, and place a `"reasoning"` field first inside strict JSON schemas (`response_format={"type": "json_object"}`, `temperature=0`) to combine Chain-of-Thought accuracy with 100% machine-parseable outputs.
