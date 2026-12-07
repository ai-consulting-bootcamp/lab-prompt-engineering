# Prompt Engineering Lab Proof

- **Notebook Link:** [Prompt Engineering Lab Notebook](./prompt_engineering_lab.ipynb)

## 1. Final Improved Prompts (`V3`) & Sample Inputs

### Task 1: Sentiment Analysis (Few-Shot + Single-Word Constraint)
```python
sentiment_prompt_v3 = """Classify the sentiment of the customer message as Positive, Negative, or Neutral. Respond with one word only.

Message: "The app crashes every time I try to check out."
Sentiment: Negative

Message: "My package arrived on Tuesday."
Sentiment: Neutral

Message: "Best customer support I have ever experienced!"
Sentiment: Positive

Message: "I love this product! It's exactly what I needed."
Sentiment:"""
```

### Task 2: Product Description (Few-Shot Template + Low Temperature)
```python
product_prompt_v3 = """Write a concise product description following the EXACT structure, tone, and length of the example below. Do not invent a brand name.

Example Input: USB-C Hub, $39.99, features: 7-in-1 ports, aluminum body, plug-and-play
Example Output:
HEADLINE: Expand Your Laptop Connectivity Instantly
BENEFITS:
- 7-in-1 Versatility: Connects HDMI, USB 3.0, and SD cards simultaneously.
- Durable Build: Lightweight aluminum shell resists daily wear and tear.
- Plug-and-Play: Works immediately on Mac and Windows without drivers.
CTA: Upgrade your workspace today for just $39.99.

Input: Wireless Mouse, $29.99, features: ergonomic shape, reliable 2.4GHz wireless connection, long battery life
Output:"""
```

### Task 3: Data Extraction (Chain-of-Thought + XML-Delimited JSON)
```python
extraction_prompt_v3 = """Extract structured information from the customer feedback below.

Step 1: Inside <reasoning></reasoning> tags, briefly identify the order/item ID, order date, delivery speed, and any packaging or product issues (use "none" if no issue is mentioned).
Step 2: Inside <json></json> tags, output ONLY valid JSON with these exact keys:
- "order_id" (string, digits only)
- "order_date" (string)
- "delivery_speed" (string)
- "packaging_issue" (string)

Customer feedback: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."
"""
```

## 2. Empirical Evidence & Final Outputs (15-Run Benchmark)

All three `V3` prompts exceeded the **>80% consistency** benchmark across 15 runs:

- **Sentiment Analysis (`V3`):** **100.0% exact-match consistency (15/15 runs)** — Output: `Positive`
- **Data Extraction (`V3`):** **100.0% valid `<json>` schema compliance (15/15 runs)** and **93.3% exact string match (14/15 runs)** — Output:
  ```json
  {"order_id": "12345", "order_date": "March 15th", "delivery_speed": "fast", "packaging_issue": "damaged"}
  ```
- **Product Description (`V3`):** **100.0% structural template compliance (15/15 runs)** — Sample Output:
  ```text
  HEADLINE: Experience Comfort and Precision in Every Click
  BENEFITS:
  - Ergonomic Design: Fits comfortably in your hand for extended use.
  - Reliable Connection: 2.4GHz wireless ensures uninterrupted performance.
  - Long Battery Life: Stay powered for months on a single set of batteries.
  CTA: Enhance your productivity today for just \$29.99.
  ```

## 3. Failure / Limitation Encountered

- **Exact String Matching vs. Creative Wording & Casing Variance:** Even with a strict Few-Shot template and `temperature=0.2`, open-ended generation (Product Description `V3`) still produced 14/15 unique exact strings due to minor synonym choices in headlines/bullets, while structural compliance remained 100%. Similarly, in Data Extraction `V3`, 1 of 15 runs capitalized `"Damaged"` instead of `"damaged"`, demonstrating that production pipelines should pair structured prompts with programmatic normalization (such as `.lower()`) and schema validation rather than relying on raw string equality alone.
