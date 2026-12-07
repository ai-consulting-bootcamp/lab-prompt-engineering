# Lab proof: Prompt Engineering

## Goal and artifact

The goal is to improve prompt reliability through repeated tests and measured revisions.

| Artifact | What it holds |
|---|---|
| [`prompt_engineering_lab.ipynb`](./prompt_engineering_lab.ipynb) | Setup, helpers (`call_openai`, `run_repeated`, `save_runs`, `consistency`, `run_and_record`), and every test cell with its saved output |
| [`results/runs.csv`](./results/runs.csv) | One row per model call: step, task, prompt version, model, temperature, run number, full output |
| [`results/step5_failure_analysis.csv`](./results/step5_failure_analysis.csv) | The Step 5 failure analysis table for the v1 prompts |
| [`results/step13_final_report.csv`](./results/step13_final_report.csv) | The Step 13 comparison: every version and every input, with passes and consistency |

**Test settings (all baseline runs):** model `gpt-4o-mini`, `temperature=1.0` (the API default). Temperature 0 is held back as a later fix, so the baseline shows real run-to-run variation.

**Consistency metric:** share of runs that match the most common output exactly (whitespace-trimmed). 100% means every run was identical. For generation tasks this is strict, so format and field observations are recorded alongside it.

## Run and evidence

### Step 1: Setup
**Run performed:** Notebook setup cell.
**Evidence/output:** `Setup complete. No API request has been made.`

### Step 2: Initial prompts (1 run each)

| Task | Prompt (v1) | Output (summary) |
|---|---|---|
| Sentiment | `Classify this customer message: "I love this product! It's exactly what I needed."` | `This customer message can be classified as **Positive Feedback** or **Customer Satisfaction**.` |
| Product description | `Create a product description for a wireless mouse that costs $29.99.` | 286-word markdown description titled `**Wireless Ergonomic Mouse - $29.99**` with 6 feature bullets |
| Data extraction | `Extract information from this customer feedback: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."` | Bullets: `Item ordered: #12345`, `Order date: March 15th`, `Delivery experience: Fast`, `Packaging condition: Damaged` |

All three prompts returned a response. Full outputs are in notebook cells for Step 2 and in `results/runs.csv` (step 2).

### Step 3: 5 runs per prompt

| Task | Runs | Unique outputs | Consistency |
|---|---|---|---|
| Sentiment | 5 | 4 | 40% |
| Product description | 5 | 5 | 20% |
| Data extraction | 5 | 5 | 20% |

**Format consistent?** No. Sentiment switched between `**bold**`, `"quoted"` and lower-case labels, and one run added an extra explanatory sentence. Extraction sometimes opened with "Here are the extracted details…" and sometimes started straight with bullets.
**Content consistent?** Partly. Sentiment always meant "positive", but the labels varied (`Customer Satisfaction`, `Satisfaction Comment`, `satisfaction`). Extraction always found the same 4 facts, but the order ID came back as `#12345` or `12345` and the field was named `Order Number` or `Item Number`.
**Types of variation:** label wording, markdown style, preamble text, field names, ID formatting. In the product description, each run invented a different product name (GlidePro, SwiftClick, SleekConnect, Wireless Comfort Mouse) and a different feature list.

### Step 4: 10 runs per prompt

| Task | 5-run consistency (unique) | 10-run consistency (unique) |
|---|---|---|
| Sentiment | 40% (4) | 10% (10) |
| Product description | 20% (5) | 10% (10) |
| Data extraction | 20% (5) | 10% (10) |

Sentiment, all 10 runs:

```
1  This customer message can be classified as **Positive Feedback** or **Customer Satisfaction**.
2  This customer message can be classified as "Positive Feedback" or "Customer Satisfaction."
3  The customer message can be classified as "Positive Feedback."
4  The customer message can be classified as **Positive Feedback/Customer Satisfaction**.
5  The customer message can be classified as **positive feedback** or **customer satisfaction**.
6  This customer message can be classified as **positive feedback** or **satisfaction**.
7  The customer message can be classified as **Positive Feedback**.
8  This customer message can be classified as positive feedback or a positive review.
9  This customer message can be classified as **positive feedback** or **customer satisfaction**.
10 The customer message can be classified as "Positive Feedback" or "Customer Satisfaction."
```

**What 10 runs showed that 5 did not:**
- **Sentiment:** every run was different. The model never used the required label set (positive / negative / neutral). It gave two labels in 8 of 10 runs and one label in 2 of 10, so the label count is not stable either.
- **Data extraction:** new field names appeared (`Issue: Damaged packaging`, `Delivery Status`, `Delivery`), so packaging damage moved from a "condition" field into an "issue" field. New openers appeared too (`Sure! Here's…`, `Customer Feedback Summary:`). Code that parses this output would break.
- **Product description:** length ranged from 203 to 321 words. The model added features nobody asked for (Bluetooth, adjustable DPI, customizable buttons) and a "Specifications" section in one run. Product names changed every run; "SwiftClick" came up 4 times across Steps 3–4.

Full outputs for every run are in the Step 4 notebook cell and in `results/runs.csv` (step 4).

### Step 5: 15 runs per prompt and failure analysis

**Run performed:** `run_and_record(5, task, "v1", prompt, runs=15)` for each v1 prompt, then rule-based checks (`check_sentiment`, `check_product`, `check_extraction`) over the 15 outputs. Raw outputs are in `results/runs.csv` (step 5). The check table is saved to [`results/step5_failure_analysis.csv`](./results/step5_failure_analysis.csv).

**Consistency across 5 / 10 / 15 runs (exact match):**

| Task | 5 runs | 10 runs | 15 runs | Unique outputs at 15 |
|---|---|---|---|---|
| Sentiment | 40% | 10% | 20% | 12 / 15 |
| Product description | 20% | 10% | 7% | 15 / 15 |
| Data extraction | 20% | 10% | 13% | 13 / 15 |

**Failure analysis table (15 runs, v1 prompts):**

| Task | Check | Result | Failure pattern |
|---|---|---|---|
| Sentiment | Answer is only `positive` / `negative` / `neutral` | **0 / 15** | Never uses the required label set |
| Sentiment | Gives more than one label | 14 / 15 | Hedges: "Positive Feedback **or** Customer Satisfaction" |
| Sentiment | Full sentence instead of a label | 15 / 15 | Always wraps the answer in "This customer message can be classified as…" |
| Sentiment | Uses markdown bold | 6 / 15 | Switches between `**bold**`, `"quotes"` and plain text |
| Product description | Word count | 213 – 343 (avg 292) | No length control; varies by 130 words |
| Product description | Distinct product titles | 13 / 15 | Renames the product almost every run |
| Product description | Invents a brand name (GlidePro, SwiftClick, SwiftConnect…) | 6 / 15 | Adds a "Product Name:" line with a made-up brand |
| Product description | Invents specs (2.4 GHz, 33 ft range, DPI, 12-month battery, programmable buttons) | 15 / 15 | States specs that were never given, a factual-accuracy risk |
| Product description | Price $29.99 present | 15 / 15 | (passes) |
| Data extraction | Valid JSON | **0 / 15** | Always markdown bullets; not machine-readable |
| Data extraction | Starts with a preamble | 12 / 15 | "Here is the extracted information…", "Customer Feedback Summary:" |
| Data extraction | Order ID kept as `#12345` | 10 / 15 | ID format flips between `#12345` and `12345` |
| Data extraction | Packaging reported as an `Issue` field | 3 / 15 | Field names drift: `Order Number` / `Item Ordered` / `Order Item` / `Item Number`; `Delivery Speed` / `Delivery` / `Delivery Experience` |
| Data extraction | All 4 facts found (ID, date, fast delivery, damaged packaging) | 15 / 15 | (passes) |

**What 15 runs added beyond 10:**
- Consistency did not get better with more runs; it stayed between 7% and 20%. Every task still produces a new output on most runs, so the v1 prompts have no stable form.
- **Sentiment:** the content is reliable (always positive) but the format never is. Code expecting one word would fail on every run.
- **Product description:** this was the first step to measure invented specs, and they appear in every run. The model fills gaps with plausible but unverified facts.
- **Data extraction:** this is the opposite of sentiment. The facts are always correct, but the structure (field names, ID format, wrapper text) changes, so no fixed parser could read it.

**What to fix next (Steps 6–8):**
- **Sentiment:** require a single lower-case word from the fixed set, with no explanation.
- **Product description:** set a word range and fixed sections, and say "use only the facts given".
- **Data extraction:** specify a JSON schema with fixed keys and an ID format.

### Step 6: Improve the sentiment prompt (v2)

**Change made:** only the prompt. The message, model (`gpt-4o-mini`) and temperature (1.0) are the same as Step 5. v2 adds a role, the fixed label set, and three rules (label only and lower case; exactly one label; no explanation or formatting). There are no examples yet; few-shot is Step 9.

```
You are a sentiment classifier for customer service messages.

Classify the sentiment of the customer message below as exactly one of these labels:
positive, negative, neutral

Rules:
- Respond with the label only, in lowercase.
- Use exactly one label. Do not combine or hedge between labels.
- Do not add explanation, punctuation, quotes, or formatting.

Customer message: "I love this product! It's exactly what I needed."
```

**Run performed:** `run_and_record(6, "sentiment", "v2", sentiment_prompt_v2, runs=15)`, then `compare_versions` applied the Step 5 checks to both versions.
**Evidence:** all 15 runs returned exactly `positive` (raw outputs in `results/runs.csv`, step 6).

| Check (15 runs) | v1 (Step 5) | v2 (Step 6) |
|---|---|---|
| Answer is only positive / negative / neutral | 0 / 15 | **15 / 15** |
| More than one label | 14 / 15 | 0 / 15 |
| Uses markdown | 6 / 15 | 0 / 15 |
| Full sentence instead of a label | 15 / 15 | 0 / 15 |
| Exact-match consistency | 20% (12 unique) | **100% (1 unique)** |

**Observation:** every v1 failure came from the prompt being unclear about the format, not from the model misreading the message. Naming the allowed labels and banning hedging was enough to fix all four checks, at temperature 1.0 and with no examples.

**Limitation:** the test message is clearly positive, so this proves the format is fixed, not that classification is accurate. Mixed or neutral messages ("Delivery was fast but the box was damaged") are untested until Step 12.

### Step 7: Improve the product description prompt (v2)

**Change made:** only the prompt. The facts (wireless mouse, $29.99), model and temperature 1.0 are unchanged. v2 adds:
- **Structure:** a fixed title line, a 2–3 sentence paragraph, exactly 3 bullets, and a closing line with the price.
- **Length:** 80–120 words.
- **Style:** friendly, clear, addressed to "you", plain text only.
- **Constraint:** use only the given facts, with no specs and no brand names.

```
Write a product description for an online store.

Product facts (use ONLY these; do not add any other specs, numbers, features, or brand names):
- Product: wireless mouse
- Price: $29.99

Structure (follow exactly):
1. First line: Wireless Mouse - $29.99
2. One paragraph of 2-3 sentences on everyday benefits of a wireless mouse.
3. Exactly 3 bullet points, each starting with "- ".
4. Last line: one call-to-action sentence that includes the price.

Length: 80-120 words in total.

Style guidelines:
- Friendly, clear, and confident; written for everyday home and office users.
- Address the reader as "you".
- Plain text only: no markdown bold, headings, or emojis.
- Do not invent a brand or model name.
- Do not state technical specs (connection type, range, DPI, battery life, buttons, sensors) because none were provided.
```

**Run performed:** `run_and_record(7, "product_description", "v2", product_prompt_v2, runs=15)`. I added structure checks (`check_product_structure`) and applied them to v1 and v2 alike.

| Check (15 runs) | v1 (Step 5) | v2 (Step 7) |
|---|---|---|
| Word count range | 213–343 | **70–90** |
| Within 80–120 words | 0 / 15 | 10 / 15 |
| Title line exactly `Wireless Mouse - $29.99` | 0 / 15 | **15 / 15** |
| Exactly 3 bullets | 0 / 15 | **15 / 15** |
| No markdown | 0 / 15 | **15 / 15** |
| Invented brand name | 6 / 15 | 0 / 15 |
| Invented specs (2.4 GHz, 33 ft, DPI, 12 months…) | 15 / 15 | **0 / 15** |
| Any tech-spec word (USB, battery, sensor, buttons…) | 15 / 15 | 0 / 15 |
| Price present | 15 / 15 | 15 / 15 |
| Exact-match consistency | 7% | 7% |

Sample v2 output (run 15, 82 words):

```
Wireless Mouse - $29.99
Upgrade your workspace with a wireless mouse that enhances your efficiency and gives you the freedom to move without the clutter of cords. Perfect for everyday tasks, it allows you to navigate seamlessly, whether you're working from home or at the office.

- Enjoy greater mobility and comfort while using your computer.
- Simplify your workspace with a cord-free design.
- Experience increased productivity with smooth, precise control.

Don't miss out on this essential accessory for just $29.99!
```

**Observations:**
- The structure and "facts only" rules worked: every run has the same layout and none invent specs or brand names. The length spread shrank from 130 words to 20.
- **New failure:** 5 of 15 runs fell short of the 80-word minimum (70, 70, 75, 75, 79). The model treats the range as a ceiling more than a floor. A fix to try in Step 11 is a per-section length (e.g. "each bullet 10–15 words") or an example of the right length.
- Exact-match consistency stayed at 7%, which is expected: wording should vary in a generation task. The structure checks are the right measure here, not exact matches.
- **Borderline:** one run said "easy plug-and-play setup", which hints at a receiver that wasn't in the facts. The spec checks didn't catch it, because a keyword list can't cover every implied claim.

### Step 8: Improve the data extraction prompt (v2)

**Change made:** only the prompt. The feedback text, model and temperature 1.0 are unchanged. v2 asks for a JSON object only, with fixed keys in a fixed order, an ID format (digits only), and allowed values for the two status fields. `response_format={"type": "json_object"}` was **not** used, so the result shows what the prompt alone achieves.

```
Extract order details from the customer feedback below.

Return ONLY a JSON object: no code fences, no explanation, no text before or after it.
Use exactly these keys, in this order:
{
  "order_id": string, digits only (remove any "#"),
  "order_date": string, the date exactly as written in the feedback,
  "delivery_speed": one of "fast", "slow", "on_time", "not_mentioned",
  "packaging_condition": one of "good", "damaged", "not_mentioned"
}
If the order ID or date is not in the feedback, use null.

Customer feedback: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."
```

**Run performed:** `run_and_record(8, "data_extraction", "v2", extraction_prompt_v2, runs=15)`. I added JSON checks (`check_extraction_json`) and applied them to v1 and v2 alike, comparing against the expected answer:
`{"order_id": "12345", "order_date": "March 15th", "delivery_speed": "fast", "packaging_condition": "damaged"}`.

| Check (15 runs) | v1 (Step 5) | v2 (Step 8) |
|---|---|---|
| Parses as JSON (`json.loads`) | 0 / 15 | **15 / 15** |
| Preamble text before the data | 12 / 15 | 0 / 15 |
| Exact keys, in the required order | 0 / 15 | **15 / 15** |
| Order ID is digits only | 0 / 15 | 15 / 15 |
| Status fields use allowed values | 0 / 15 | 15 / 15 |
| All 4 values match the expected answer | 0 / 15 | **15 / 15** |
| All 4 facts present (any format) | 15 / 15 | 15 / 15 |
| Exact-match consistency | 13% (13 unique) | **100% (1 unique)** |

**Observations:**
- v1 already found the right facts; what it lacked was a contract for the output. Fixing the key names, ID format and allowed values removed every structural variation. All 15 runs were the same, parseable output.
- The model never wrapped the JSON in code fences, so the `valid_json_after_fence_strip` fallback check was not needed here. It stays in the notebook because other inputs or models may add fences.
- **Limitation:** this is one simple feedback message where every field is present. The `null` and `not_mentioned` rules are untested, as are relative dates ("last Tuesday") and messages with several items. Chain-of-Thought (Step 10) and the variations (Step 12) are where those get tested.

### Step 9: Few-shot sentiment prompt (v3)

**Change made:** v3 is v2 plus three examples, one per label; the instructions are word-for-word the same. The third example is mixed (praise and a complaint) and labelled `neutral`. That sets a rule for mixed messages which the instructions never state.

```
Examples:

Customer message: "Arrived a day early and works perfectly. Thank you!"
positive

Customer message: "It broke after two days and support never replied."
negative

Customer message: "The color is nice, but it's smaller than I expected."
neutral
```

**Runs performed (temperature 1.0, 15 runs each):**
1. v3 on the original message, compared with v1 and v2.
2. A new **mixed** message, `"The delivery was fast but the packaging was damaged."`, run with both v2 and v3. Neither prompt contains this message. The "correct" label is the one the examples teach: `neutral`.

**Original message:**

| Check | v1 (Step 5) | v2 (Step 6) | v3 (Step 9) |
|---|---|---|---|
| Answer is only a valid label | 0 / 15 | 15 / 15 | 15 / 15 |
| More than one label | 14 / 15 | 0 / 15 | 0 / 15 |
| Exact-match consistency | 20% | 100% | 100% |

**Mixed message:**

| | v2 (no examples) | v3 (few-shot) |
|---|---|---|
| Valid label only | 15 / 15 | 15 / 15 |
| Label counts | `neutral` × 15 | `neutral` × 14, `negative` × 1 |
| Exact-match consistency | 100% | 93% |

**Observations:**
- On the original message, few-shot keeps the result at 100%. v2 had already fixed the format, so there was nothing left to gain on this input.
- On the mixed message, **few-shot did not help**. v2 already chose `neutral` 15/15 without any examples, and v3 chose `neutral` 14/15 with one `negative`. One different answer in 15 runs at temperature 1.0 is too small to call a real drop, but it is clearly not an improvement.
- The lab expects few-shot to give a big jump in consistency. Here that jump already happened in Step 6, through explicit instructions. For this model and this task, a clear rule ("exactly one of positive, negative, neutral; label only") did the work that examples usually do.
- **What would show few-shot's value:** inputs where the instructions alone are ambiguous, and the examples set a rule the model would not otherwise follow. Two examples: sarcasm ("Great, it broke on day one"), or a business rule like "any damage report counts as negative". Step 12 (task variations) is the place to test that.

### Step 10: Chain-of-Thought data extraction (v3)

**Change made:** v3 keeps v2's JSON contract word for word (same keys, ID rule and allowed values; this is checked in code with an `assert`). It adds four numbered reasoning steps under `Reasoning:`, then an `Answer:` line followed by the JSON.

```
First, think step by step under the heading "Reasoning:":
1. List every order number mentioned and decide which order this feedback is about.
2. Find the date that order was placed.
3. Compare when delivery was promised (if stated) with when it arrived, then choose delivery_speed.
4. Decide whether any damage was to the packaging or to the item inside, then choose packaging_condition.

Then write "Answer:" on its own line, followed by ONLY a JSON object (no code fences), using exactly these keys, in this order:
<same JSON contract as v2>
```

v2 already scored 15/15 on the original feedback, so I also wrote a **harder** feedback message with three traps:

> "My previous order #7702 arrived fine, so I ordered again on March 3rd (order #7781). This time it was promised in 2 days but only showed up on March 12th. The box itself was in perfect shape, but the mug inside was cracked."

- **Two order IDs:** the answer is #7781.
- **Delivery speed must be worked out:** the message never says "fast" or "slow".
- **The item was damaged, not the box:** `packaging_condition` should be `good`.

Expected: `{"order_id": "7781", "order_date": "March 3rd", "delivery_speed": "slow", "packaging_condition": "good"}`

**Runs performed (temperature 1.0, 15 runs each):** v3 on the original feedback, then v2 and v3 on the hard feedback. CoT output wording always differs, so consistency is measured on the JSON after `Answer:` ("answer consistency").

**Original feedback:**

| Check | v1 (Step 5) | v2 (Step 8) | v3 CoT (Step 10) |
|---|---|---|---|
| Valid JSON answer | 0 / 15 | 15 / 15 | 15 / 15 |
| All values correct | 0 / 15 | 15 / 15 | 15 / 15 |
| Answer consistency | 13% | 100% | 100% |

**Hard feedback:**

| Check | v2 (no CoT) | v3 (CoT) |
|---|---|---|
| Valid JSON, exact keys | 15 / 15 | 15 / 15 |
| Correct order ID (7781, not 7702) | 15 / 15 | 15 / 15 |
| Correct date | 15 / 15 | 15 / 15 |
| Correct delivery speed (`slow`) | 15 / 15 | 15 / 15 |
| Correct packaging (`good`) | **0 / 15** | **2 / 15** |
| All values correct | 0 / 15 | 2 / 15 |
| Answer consistency | 100% | 87% |

**Observations:**
- Both versions handled the two-order trap and the worked-out delivery speed. `gpt-4o-mini` did those without step-by-step reasoning.
- Both failed the packaging trap. CoT moved the result only from 0/15 to 2/15.
- **The reasoning was right but the answer was wrong.** In 13 of 15 v3 runs, step 4 of the reasoning correctly says the box was fine and only the mug was damaged, and then the answer is still `"damaged"`. Example (run 4): *"The packaging was in perfect shape, but the item (the mug) inside was cracked. Thus, packaging_condition is "damaged"."*
- **Likely cause: the schema, not the reasoning.** The JSON contract has no field for damage to the item, so the model puts the only damage it found into the only damage field. CoT exposed this; it could not fix it. A fix would be an `item_condition` field, or a rule that `packaging_condition` describes the box only. That changes the contract, so it belongs in a later iteration and must be re-tested on both feedback messages.
- **Trade-off:** CoT makes each answer about 5.5× longer (648 vs 117 characters on average), and slightly less consistent (87% vs 100%). On this input it gave no accuracy gain worth that cost.

### Step 11: Few-shot + structure for the product description (v3)

**Change made:** v3 is v2's instructions word for word (checked with an `assert`), plus two worked examples at the end. The examples are for **other products**, a desk lamp ($24.99, 97 words) and a water bottle ($14.99, 103 words), so the model learns the pattern without copying content. Each example follows every v2 rule and sits mid-range, to fix the Step 7 failure: 5/15 runs under the 80-word floor.

```
Here are two examples for other products. Both follow every rule above, including the length.

Example 1
Product facts:
- Product: desk lamp
- Price: $24.99
Description:
Desk Lamp - $24.99
Make every evening task feel easier with a desk lamp that keeps your workspace bright and welcoming. [...]

- Read and write comfortably without leaning closer to the page.
- Turn a dim corner into a calm, focused place to work.
- Fit it easily into a bedroom, study, or home office.

Bring better light to your desk today for just $24.99.

Example 2  (water bottle, same layout)

Now write the description for the wireless mouse. Return only the description.
```

**Run performed:** `run_and_record(11, "product_description", "v3", product_prompt_v3, runs=15)`, at temperature 1.0. All v1/v2 checks are reused, plus three new ones: `copies_example_phrase` (any 6-word phrase shared with the examples), `mentions_example_product` (lamp/bottle leaking in), and `meets_all_rules` (title, 80–120 words, 3 bullets, no markdown, price, no specs, no brand).

| Check (15 runs) | v1 (Step 5) | v2 (Step 7) | v3 (Step 11) |
|---|---|---|---|
| Word count range | 213–343 | 70–90 | **88–98** |
| Within 80–120 words | 0 / 15 | 10 / 15 | **15 / 15** |
| Title line exact | 0 / 15 | 15 / 15 | 15 / 15 |
| Exactly 3 bullets | 0 / 15 | 15 / 15 | 15 / 15 |
| No markdown | 0 / 15 | 15 / 15 | 15 / 15 |
| Invented specs / tech-spec words | 15 / 15 | 0 / 15 | 0 / 15 |
| Copies a 6-word phrase from the examples | – | – | 0 / 15 |
| Mentions lamp or bottle | – | – | 0 / 15 |
| **Meets all rules** | 0 / 15 | 10 / 15 | **15 / 15** |
| Exact-match consistency | 7% | 7% | 7% |

Word counts: v2 `70, 70, 75, 75, 79, 82, … 90` (avg 81); v3 `88, 89, 89, 90, … 98` (avg 93).

**Observations:**
- **The examples fixed the length floor.** All 15 runs met every rule (v2: 10/15). The spread also narrowed from 20 words to 10.
- **How it fixed it: by copying the examples' shape.** In all 15 v3 runs the paragraph has 3 sentences, like both examples (v2: 2 sentences in 14/15 runs). Every v3 call to action ends "today for just $29.99." (v2: 5/15). In 7/15 runs the third sentence follows the examples' "It is a small/simple …" pattern. The extra sentence is where the extra ~12 words come from. The model did not learn "80 is a minimum"; it copied a template that happens to be long enough.
- **No content leaked.** No output shares a 6-word phrase with the examples or mentions a lamp or bottle. Using different products worked.
- **Trade-off:** the outputs are more alike. That is right for a store page with a house style, but if the examples are too short or too long, the outputs will copy that too. The examples now control the length as much as the rule does.
- **Still not caught by the keyword checks:** a few unstated claims remain, such as "ergonomic" (1/15, v2: 3/15) and "gaming" (2/15). These are mild, but a store would need a human review or a stricter "benefits only" rule to remove them.
- Exact-match consistency stays at 7%, as expected for generated text. `meets_all_rules` is the consistency measure for this task: **100%**, which passes the >80% goal.

**Checkpoint: all v3 prompts vs v1 (15 runs each, same input as v1):**

| Task | Measure | v1 | v3 |
|---|---|---|---|
| Sentiment (Step 9) | Valid single label | 0 / 15 | 15 / 15 |
| Product description (Step 11) | Meets all rules | 0 / 15 | 15 / 15 |
| Data extraction (Step 10) | Valid JSON, all values correct | 0 / 15 | 15 / 15 |

On the original inputs all three tasks went from 0% to 100%. The harder inputs (mixed sentiment, the three-trap feedback) are where v3 still falls short. Step 12 covers those.

### Step 12: Task variations

**What was tested:** each task got three new inputs, each built to test something the earlier steps did not cover. Each ran 15 times at temperature 1.0, 180 calls in all. Every output is saved in `results/runs.csv` (step 12). The notebook prints summaries only.

#### Sentiment (v3, few-shot)

| Variation | Message | Expected | Valid label | Correct |
|---|---|---|---|---|
| Sarcasm | "Great, it broke on day one. Exactly what I wanted." | negative | 15 / 15 | 15 / 15 |
| No opinion | "Can I change the delivery address for order 4521?" | neutral | 15 / 15 | 15 / 15 |
| Spanish | "El producto llegó roto y nadie responde mis correos." | negative | 15 / 15 | 15 / 15 |

**Works:** v3 read the sarcasm correctly, did not invent a feeling for a plain question, and answered in the English label set for a Spanish message. **Needs no change** for these inputs.

#### Product description (v3, few-shot + structure)

**Adjustment needed before testing:** v3 could not be reused as written. The mouse appears in 4 places: the facts, the title line, the "everyday benefits of a wireless mouse" line, and the final instruction. The spec rule also listed mouse specs (DPI, buttons) and said "because none were provided", which contradicts a product that has specs. I made a `product_v3_for(name, price, facts)` template. It swaps those 4 places and replaces the spec rule with a general one: *"Do not state any technical specs, measurements, materials, or features that are not in the product facts."* Each swap asserts that the old text appears exactly once. That assert caught a leftover "wireless mouse" in a dry run before any API call.

| Check (15 runs) | Yoga mat $39.99 | Speaker $49.99 + 2 specs | Office chair $249.00 |
|---|---|---|---|
| Word count range | 93–105 | 92–112 | 89–102 |
| Title, 80–120 words, 3 bullets, no markdown, price | 15 / 15 each | 15 / 15 each | 15 / 15 each |
| A number not in the facts | 0 / 15 | 0 / 15 | 0 / 15 |
| Copies the examples or mentions a mouse | 0 / 15 | 0 / 15 | 0 / 15 |
| Unstated claim from a "risky words" list | 1 / 15 ("grip") | 1 / 15 ("pair") | 0 / 15 |
| Given facts used | – | "12 hours" 15/15, "waterproof" 14/15, **"IPX7" 0/15** | – |

**Works:** the template carries the structure, length and "facts only" rule to new products and prices. The chair had no "ergonomic", "lumbar" or "adjustable" claims in any run, although those are the most likely ones to be invented for a chair.

**Needs adjustment:** the model turns given spec codes into plain words. "Waterproof (IPX7)" became "waterproof design" in every run, and the rating code was dropped. A store that has to show the exact rating needs a rule such as *"include every product fact word for word"*. My `uses_all_given_facts` check counted this as 0/15, which is too strict a summary: the facts were used, just not word for word.

#### Data extraction (v2 vs v3 CoT)

| Variation | Feedback | All values correct v2 | All values correct v3 CoT |
|---|---|---|---|
| Missing fields | "The delivery was really slow and the box arrived crushed." | 15 / 15 | 15 / 15 |
| Relative date | "I placed order #5521 last Tuesday and it arrived the next day. The box was fine." | 15 / 15 | **0 / 15** |
| Not mentioned | "Order 00342, placed 2/10/2024. You sent me the wrong colour." | 15 / 15 | **9 / 15** |

Answer consistency: v2 100% on all three; v3 100%, 67%, 60%.

**Works:** v2 got every field right in all 45 runs: `null` for a missing ID and date, the relative date kept as written, `not_mentioned` for absent fields, and the leading zeros in "00342" kept.

**CoT made the answers worse, and the reasoning shows why:**
- **Relative date → `null` (15/15).** Reasoning step 2 says *"the specific date is not provided ... so we will note it as null"*. The contract says to copy the date "exactly as written", but the step "Find the date that order was placed" led the model to read "last Tuesday" as not being a date.
- **Invented promise → `on_time` (10/15).** Reasoning step 3 asks to compare the promised delivery with the actual one. The message makes no promise, so the model made one up: *"The delivery was promised for the next day, and it did arrive the next day. Thus, the delivery speed is 'on_time'."*
- **Leading zeros lost → `"342"` (6/15).** The reasoning quotes "00342" correctly, and then the answer drops the zeros.

These steps were written for the Step 10 hard message. On other inputs they push the model to answer the question the step asks, even when the message gives no answer to it. In Step 10, CoT gained 2/15 on one trap. Here it lost 6–15/15 on inputs that v2 gets right.

**Decision:** for this task and model, **v2 is the better final extraction prompt**. If CoT is kept, each step needs an exit, e.g. "if no promise is stated, do not assume one", "copy relative dates as written", and "keep order IDs as strings, including leading zeros". Then it must be re-run on all five extraction inputs.

**Summary of Step 12:**

| Task | Holds up on variations | Needs adjustment |
|---|---|---|
| Sentiment v3 | Yes, 45/45 correct | Nothing found |
| Product v3 | Yes, once made into a template | Template for any product; a word-for-word rule for spec codes |
| Extraction v2 | Yes, 45/45 correct | Item-vs-box schema gap (Step 10) still open |
| Extraction v3 CoT | No, 24/45 correct | Reasoning steps assume information the message may not contain |

### Step 13: Final evaluation and comparison

**Final prompts:** sentiment **v3** (few-shot), product description **v3** (few-shot + structure), data extraction **v2** (structured JSON). Extraction uses v2, not the v3 CoT prompt, because of the Step 12 result: CoT got 24/45 on new inputs, v2 45/45.

**Run performed:** each final prompt ran 15 more times on its original input (step 13 in `results/runs.csv`). The report is built only from saved runs, so it can be rebuilt without new API calls. It is saved to [`results/step13_final_report.csv`](./results/step13_final_report.csv).

**"Passes" means:** exactly the right label and nothing else (sentiment); every format and facts-only rule (product); all four JSON values correct (extraction). v1 is scored against the same rules, which it was never given. That is the point: it shows how far the unguided prompt was from what was needed.

**1) Improvement metrics: version comparison (original input, 15 runs each)**

| Task | Version | Passes | Exact-match consistency | Unique outputs |
|---|---|---|---|---|
| Sentiment | v1 | 0 / 15 | 20% | 12 |
| | v2 (rules) | 15 / 15 | 100% | 1 |
| | v3 (few-shot) | 15 / 15 | 100% | 1 |
| | **Final v3** | **15 / 15** | **100%** | 1 |
| Product description | v1 | 0 / 15 | 7% | 15 |
| | v2 (structure) | 10 / 15 | 7% | 15 |
| | v3 (few-shot + structure) | 15 / 15 | 7% | 15 |
| | **Final v3** | **15 / 15** | 7% (by design) | 15 |
| Data extraction | v1 | 0 / 15 | 13% | 13 |
| | v2 (JSON contract) | 15 / 15 | 100% | 1 |
| | v3 (CoT) | 15 / 15 | 100% | 1 |
| | **Final v2** | **15 / 15** | **100%** | 1 |

The fresh step-13 runs repeat the earlier results. Sentiment and extraction give the same single output as in Steps 9 and 8 (`positive`, and the same JSON). The product description again passes 15/15, as in Step 11. The results hold across separate sessions, so they are not a single lucky batch.

**2) Robustness: each final prompt on every input tested (15 runs per input)**

| Final prompt | Input | Passes |
|---|---|---|
| Sentiment v3 | original (positive) | 15 / 15 |
| | mixed (neutral) | 14 / 15 |
| | sarcasm (negative) | 15 / 15 |
| | question (neutral) | 15 / 15 |
| | Spanish (negative) | 15 / 15 |
| | **all inputs** | **74 / 75 (99%)** |
| Product v3 | wireless mouse | 15 / 15 |
| | yoga mat | 15 / 15 |
| | bluetooth speaker | 15 / 15 |
| | office chair | 15 / 15 |
| | **all inputs** | **60 / 60 (100%)** |
| Extraction v2 | original | 15 / 15 |
| | hard (3 traps) | **0 / 15** |
| | missing fields | 15 / 15 |
| | relative date | 15 / 15 |
| | not mentioned | 15 / 15 |
| | **all inputs** | **60 / 75 (80%)** |

**Observations:**
- **The >80% goal is met.** All three final prompts pass 15/15 (100%) on their original input. Sentiment and extraction also give the identical output in every run. The product description varies its wording by design, so its consistency measure is the rule pass rate, which is 100%.
- **The biggest gain came from v1 → v2 in every task:** naming the allowed outputs, the format and the "facts only" rule. Few-shot added value only where a rule alone was not enough (the product word-count floor, 10/15 → 15/15). CoT added none on this model and these inputs.
- **The one open failure is the extraction hard message, 0/15, and it is consistent.** All 15 runs give the same answer: `packaging_condition: "damaged"` when only the mug was broken. The cause is the schema gap found in Step 10: there is no field for damage to the item. Excluding that input, extraction v2 is 60/60. The fix is a schema change (an `item_condition` field, or "packaging means the box only"). It has to be re-tested on all five extraction inputs.
- **Not counted as a failure:** the product robustness pass checks layout, length, price and no invented numbers or copying. It does not require spec codes word for word. "IPX7" still appears in 0/15 speaker runs (Step 12).

## Final output

Baseline diagnosis (Steps 2–5) is complete. At 15 runs at default temperature, the v1 prompts are 7–20% consistent. Sentiment and extraction never produce the required format (0/15 valid labels, 0/15 valid JSON), and the product description invents specs in 15/15 runs.

Step 6 took sentiment from 0/15 to 15/15 valid labels (consistency 20% → 100%). Step 7 cut invented product specs from 15/15 to 0/15 and made the layout identical in 15/15 runs; 10/15 runs met the word range. Step 8 took extraction from 0/15 to 15/15 valid JSON with the correct values (consistency 13% → 100%). Step 9 (few-shot sentiment) held 15/15 on the original message but gave no gain on a mixed message (v2 15/15 `neutral`, v3 14/15). Step 10 (CoT extraction) kept 15/15 on the original feedback; on a harder message, CoT reasoning spotted the item-vs-box trap but the answer ignored it (correct packaging 2/15 vs 0/15 without CoT), which points to a gap in the schema. Step 11 (few-shot + structure product description) met every rule in 15/15 runs, up from 10/15 in v2 and 0/15 in v1. The examples fixed the 80-word floor by setting a 3-sentence template the model copied, without copying any phrases. Step 12 (task variations, 180 runs) showed that sentiment v3 and extraction v2 held at 45/45 on new inputs. Product v3 held once turned into a template, but dropped exact spec codes ("IPX7" 0/15). CoT extraction fell to 24/45, because its reasoning steps invented missing information, so v2 is the final extraction prompt.

**Final result (Step 13):** the final prompts are sentiment v3, product description v3 and extraction v2. Each passes 15/15 on its original input, against 0/15 for v1, which meets the >80% consistency goal. Across every input tested, they pass 74/75 (sentiment), 60/60 (product) and 60/75 (extraction). The 15 extraction failures are all the same item-vs-box schema gap.

## Limitation

An earlier run of the same prompts at `temperature=0` gave the identical sentiment answer 10 times. That made the prompt look stable, when it was actually stuck on the wrong label set. Repeated tests only show failures if the sampling settings allow variation.

The exact-match metric is also too strict for the product description: two good descriptions will never match word for word. That task needs a field-level check (length range, required sections, price present) to measure improvement fairly.

## Reusable rule

Change one prompt variable at a time, keep the test input, model and temperature fixed, record every output to a file, and only then claim an improvement.
