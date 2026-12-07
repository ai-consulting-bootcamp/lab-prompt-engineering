# Lab Proof: Prompt Engineering Lab

## Entry point and linked artifacts
Workflow: simple v1 prompt → repeated runs (5, 10, 15) → failure analysis → v2 (clear format and constraints) → v3 (few-shot / Chain-of-Thought / structure) → task variations → final comparison.

- Notebook with all code and observations: [prompt_engineering_lab.ipynb](./prompt_engineering_lab.ipynb)
- Screenshots of each run: [proof_images/](./proof_images/)
- Saved results: [outputs/](./outputs/)

## 1. Lab goal and file changed
Goal: improve the three TechFlow Solutions chatbot prompts (sentiment analysis, product description, data extraction) by testing each prompt many times and fixing the failure patterns.
Files: `prompt_engineering_lab.ipynb`.

## 2. One run and its evidence
Run: Step 1 code cells in `prompt_engineering_lab.ipynb`. I imported `OpenAI`, `load_dotenv`, `ThreadPoolExecutor` and `Counter`, created the OpenAI client from the key in `.env`, and set `MODEL = "gpt-4o-mini"` (the model of the lessons notebook, used for the whole lab). I added the lesson helpers `call_openai` (`temperature=0.7` by default) and `display_response`, and wrote three helpers myself: `run_n(prompt, n)` runs the same prompt `n` times at the same time (5 workers), `consistency(responses)` gives the share of the most common response, and `pass_rate(responses, check)` gives the share of responses that pass a format check. This step makes no API call, so it cost nothing.

Result: the key check printed `True` (the key itself is never printed) and the last cell printed `✅ Setup complete! OpenAI client initialized.` I tested the three helpers with fake responses and no API calls: `consistency(["Positive", "positive.", "Negative", "Error: x", "positive"])` gave 3 unique responses, 1 error and 50.0% consistency, so failed calls are not counted as responses and `"positive."` with a full stop counts as a different response. My first run of the helper cell failed with `SyntaxError: unterminated f-string literal` in `display_response`: a `\n` inside `print(f"\n{'='*60}")` had become a real line break when I pasted the code. After I put the `\n` escapes back, the cell ran.

![Step 1 output](proof_images/step1_setup.png)

Run: Step 2 code cells in `prompt_engineering_lab.ipynb`. I wrote three zero-shot v1 prompts and tested each once with `call_openai` (`gpt-4o-mini`, `temperature=0.7`): `sentiment_prompt_v1` ("Classify this customer message: "I love this product! It's exactly what I needed.""), `product_prompt_v1` ("Create a product description for a wireless mouse that costs $29.99.") and `extraction_prompt_v1` ("Extract information from this customer feedback: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged.""). The prompts set no categories, fields, length or output format. Each test was one API call, so the cost is very small.

Result: all three prompts returned a response (1.6 s, 5.4 s and 1.8 s), but none is in a usable format.
- Sentiment: "The customer message can be classified as **positive feedback** or **satisfaction**." This is a sentence with two labels, and neither is one of the client's three categories (positive, negative, neutral).
- Product description: a long answer with a bold title, an intro paragraph, 6 bullet points under "Key Features" and a closing sentence. It also made up details that were not in the prompt ("2.4GHz", "up to 33 feet", "one AA battery (included)", "a range of chic colors").
- Data extraction: a Markdown list with an intro sentence: Order Number #12345, Order Date March 15th, Delivery Speed Fast, Packaging Condition Damaged. The content is right, but the format is not fixed and the model chose the field names.

One run each shows the format problems, but not how much the answers vary between runs. Steps 3 to 5 test that.

![Step 2, task 1: sentiment v1 output](proof_images/step2_task1.png)

![Step 2, task 2: product description v1 output](proof_images/step2_task2.png)

![Step 2, task 3: data extraction v1 output](proof_images/step2_task3.png)

Run: Step 3 code cells in `prompt_engineering_lab.ipynb`. I ran each of the three v1 prompts from Step 2 five times with the same input, using `run_n(prompt, 5)` (`gpt-4o-mini`, `temperature=0.7`, 15 API calls in total, 0 errors, about 8 seconds, a few cents at most). I printed every response with `display_response` and then computed `consistency(...)` and the word count of each run. The responses are in the variable `runs_5`.

Result:

| Prompt | Unique responses | Consistency | Length in words per run |
|---|---|---|---|
| Sentiment v1 | 4 of 5 | 40.0% | 12, 9, 9, 12, 12 |
| Product description v1 | 5 of 5 | 20.0% | 296, 269, 337, 249, 303 |
| Extraction v1 | 4 of 5 | 40.0% | 26, 26, 26, 20, 27 |

- Sentiment: the meaning is always positive, but the answer is always a sentence and not one label. The wording ("The" or "This customer message"), the bold markers or quotes, and the number of labels change: 3 of 5 runs give two labels ("positive feedback" or "customer satisfaction").
- Product description: 5 different texts of 249 to 337 words. The model invents 4 different product names in 5 runs (SwiftClick, Wireless Ergonomic Mouse twice, Wireless Freedom, Wireless Comfort), and so do the invented specs (battery "up to 12 months" in 3 runs, "33 feet" in 2 runs, DPI settings only in run 4). Runs 3 and 5 add a "Why Choose..." section and the others do not.
- Extraction: the values are the same in all 5 runs, but run 2 uses other field names ("Item Number", "Issue: Damaged packaging") and the intro sentence changes in 3 ways.
- The 40% for sentiment and extraction comes from only 2 identical runs each. Exact matching also counts a full stop or a different intro sentence as a different answer, even when the content is the same.

![Step 3, part 1: the 5 runs of each v1 prompt](proof_images/step3_part1.png)

![Step 3, part 2: consistency and length of the 5 runs](proof_images/step3_part2.png)

Run: Step 4 code cells in `prompt_engineering_lab.ipynb`. I ran each v1 prompt 10 times with the same input, using `run_n(prompt, 10)` (`gpt-4o-mini`, `temperature=0.7`, 30 API calls in about 17 seconds, 0 errors, a few cents at most), and saved the responses in `runs_10`. Then I compared `consistency(...)` of the 5-run and the 10-run test, and listed the different sentiment answers and the field names of the extraction runs.

Result:

| Prompt | 5 runs: unique / consistency | 10 runs: unique / consistency | Length in words (10 runs) |
|---|---|---|---|
| Sentiment v1 | 4 / 40.0% | 7 / 20.0% | 11 to 13, one run with 26 |
| Product description v1 | 5 / 20.0% | 10 / 10.0% | 224 to 326 |
| Extraction v1 | 4 / 40.0% | 6 / 50.0% | 26 (one run 25) |

- Sentiment: 7 different answers in 10 runs, none more than 2 times. All 10 give "positive feedback" with a second label ("customer satisfaction", "satisfaction", "a positive review"), so no run is a single label. One run adds an extra sentence after the label.
- Product description: all 10 texts are different, between 224 and 326 words.
- Extraction: 3 runs put the colon inside the bold marker (`**Order Number:**`) and 7 outside. One run has no bold field items (another format), and one run uses "Issue" instead of "Packaging Condition".
- More runs showed more failure patterns (the unique count went up for all three prompts), but the consistency percentage did not always drop: sentiment 40% to 20%, product 20% to 10%, extraction 40% to 50%. The sentiment 40% and 20% are both 2 identical answers, and the product 20% and 10% are the lowest possible, so the percentage alone says little here.

![Step 4, part 1: the 10 runs](proof_images/step4_part1.png)

![Step 4, part 2: comparison of the 5-run and 10-run tests](proof_images/step4_part2.png)

![Step 4, part 3: sentiment answers and extraction field names](proof_images/step4_part3.png)

Run: Step 5 code cells in `prompt_engineering_lab.ipynb`. I ran each v1 prompt 15 times with `run_n(prompt, 15)` (`gpt-4o-mini`, `temperature=0.7`, 45 API calls in about 28 seconds, 0 errors, a few cents at most). I put every run of the 5-, 10- and 15-run tests into one pandas table, `results` (90 rows: `task`, `version`, `test`, `run`, `output`, `failure`), and saved it as [outputs/results_v1.csv](outputs/results_v1.csv). The `failure` column comes from my function `find_failures`, which labels each response with a few words (for example "two labels", "not JSON", "invented specs"). Then I computed `consistency(...)` for each task and test, and counted the failure labels of the 15-run test.

Result:

| Prompt | 5 runs | 10 runs | 15 runs | Unique responses (15 runs) |
|---|---|---|---|---|
| Sentiment v1 | 40.0% | 20.0% | 20.0% | 9 |
| Product description v1 | 20.0% | 10.0% | 6.7% | 15 |
| Extraction v1 | 40.0% | 50.0% | 53.3% | 6 |

Failure analysis (15 runs):

| Prompt | Runs | Consistency | Unique responses | Failure pattern |
|---|---|---|---|---|
| Sentiment v1 | 15 | 20.0% | 9 | Never a single label (15 of 15); two labels in 13 of 15 ("positive feedback" or "customer satisfaction"); bold markers in 7 of 15 |
| Product description v1 | 15 | 6.7% | 15 | All 15 texts differ; always too long (257 to 335 words); invented specs (GHz, AA battery, feet, DPI, months) in 15 of 15; bold markers in 15 of 15 |
| Data extraction v1 | 15 | 53.3% | 6 | Not JSON (15 of 15); intro sentence before the list (15 of 15); bold markers in 14 of 15; 1 run with another field name ("Item Number") |

- With more runs the number of unique responses grows for all three prompts. Consistency fell for sentiment and product description, and rose for extraction (8 of 15 runs have exactly the same text). None of the three v1 prompts reaches the lab's target of more than 80%.
- "Too long", "not JSON" and "intro sentence" are 15 of 15 because v1 never asked for a length or for JSON, so they show what v2 has to ask for. The failure labels come from simple text rules that I wrote, not from reading each run, and the numbers are for one input per task and one model.

![Step 5, part 1: the 15 runs](proof_images/step5_part1.png)

![Step 5, part 2: failure labels and the results table](proof_images/step5_part2.png)

![Step 5, part 3: CSV saved and consistency for 5, 10 and 15 runs](proof_images/step5_part3.png)

![Step 5, part 4: failure patterns of the 15-run test](proof_images/step5_part4.png)

Run: Step 6 code cells in `prompt_engineering_lab.ipynb`. I rewrote the sentiment prompt as `sentiment_prompt_v2`: it names the task ("Classify the sentiment of the customer message below"), gives the allowed labels (exactly one of positive, negative, neutral) and asks for one lowercase word only, with no punctuation, explanations or formatting. The test message is the same as in v1. I ran it once and then 15 times with `run_n(sentiment_prompt_v2, 15)` (`gpt-4o-mini`, `temperature=0.7`, 16 API calls, 0 errors, a few cents at most), added the runs to the `results` table as `version = "v2"` and saved them in [outputs/results_v2.csv](outputs/results_v2.csv). Then I compared the v1 and v2 runs with `consistency(...)` and the failure labels.

Result: the single test returned `positive`. In the 15 runs all 15 answers are `positive`.

| Version | Runs | Unique responses | Consistency | Failures (15 runs) |
|---|---|---|---|---|
| Sentiment v1 | 15 | 9 | 20.0% | not a single label 15, two labels 13, bold markers 7 |
| Sentiment v2 | 15 | 1 | 100.0% | none |

- Consistency went from 20.0% to 100.0% and all three v1 failure patterns are gone. The answer is also correct, because the message is positive. This meets the target of more than 80% for this prompt.
- I changed three things at once (task wording, allowed labels, one-word constraint), so I cannot say which one helped most. The test is one clearly positive message, which is the easiest case, so whether v2 still works on negative, neutral and mixed messages is for Step 12.

![Step 6, part 1: sentiment v2 prompt and one test](proof_images/step6_part1.png)

![Step 6, part 2: 15 runs added to the results table](proof_images/step6_part2.png)

![Step 6, part 3: sentiment v1 against v2](proof_images/step6_part3.png)

Run: Step 7 code cells in `prompt_engineering_lab.ipynb`. I rewrote the product description prompt as `product_prompt_v2` for the same product as in v1 (wireless mouse, $29.99). It asks for a fixed structure (`Headline:` of at most 8 words, `Description:` of exactly 2 sentences, `Features:` with exactly 3 bullets), a length of 50 to 70 words in total, a friendly and professional plain-text style (no bold or markdown), and no invented specifications. I tested it once and then ran it 15 times with `run_n(product_prompt_v2, 15)` (`gpt-4o-mini`, `temperature=0.7`, 16 API calls, 0 errors, a few cents at most). I added the runs to the `results` table as `version = "v2"` and saved them in [outputs/results_v2.csv](outputs/results_v2.csv). The function `product_v2_failures` checks the length, the structure, bold markers and invented specs. I measured the v1 and the v2 runs with the same rules. At the start of this step the kernel had restarted (`NameError: name 'call_openai' is not defined`), so I ran the Step 1 cells again and reloaded the saved runs from the two CSV files instead of paying for the v1 runs again.

Result: the single test returned 51 words in the requested structure.

| Version | Unique texts | Length in words | Pass rate | Failures (15 runs) |
|---|---|---|---|---|
| Product v1 | 15 of 15 | 257 to 335 | 0.0% | outside 50-70 words 15, wrong structure 15, bold markers 15, invented specs 15 |
| Product v2 | 15 of 15 | 48 to 60 | 86.7% (13 of 15) | outside 50-70 words 2 |

- The length went from 257-335 words to 48-60 words, and structure, bold markers and invented specs failed in 0 of 15 runs. The 2 failures are runs with 48 and 49 words, just under the minimum of 50. The pass rate of 86.7% is above the 80% target.
- The exact-match consistency is still 0% (15 different texts), as expected for a generation task: the format is stable and the wording still varies (the headline "Effortless Control with Our Wireless Mouse" appears in 7 of the 15 runs).
- Limits: `product_v2_failures` does not check the headline length or the number of sentences, and the invented-specs check looks only for a few words (GHz, AA batter, feet, DPI, months). The single test still has soft claims that are not in the prompt ("Ergonomic shape for comfortable grip", "Compatible with multiple devices"). I changed four things at once, so I cannot say which one helped most.

![Step 7, part 1: reload of the saved runs after the kernel restart](proof_images/step7_part1.png)

![Step 7, part 2: product v2 prompt and one test](proof_images/step7_part2.png)

![Step 7, part 3: failure rules and 15 runs added to the results table](proof_images/step7_part3.png)

![Step 7, part 4: product v1 against v2](proof_images/step7_part4.png)

Run: Step 8 code cells in `prompt_engineering_lab.ipynb`. I rewrote the extraction prompt as `extraction_prompt_v2` for the same customer feedback as in v1. It asks for a JSON object with exactly four keys (`order_number`, `order_date`, `delivery`, `packaging`), gives the allowed values for delivery ("fast", "slow", "unknown") and packaging ("damaged", "intact", "unknown"), and asks for the JSON only, with no explanation and no markdown code fences. I tested it once and then ran it 15 times with `run_n(extraction_prompt_v2, 15)` (`gpt-4o-mini`, `temperature=0.7`, 16 API calls, 0 errors, a few cents at most, no `response_format`). I added the runs to the `results` table as `version = "v2"` and saved them in [outputs/results_v2.csv](outputs/results_v2.csv). The function `extraction_v2_failures` checks code fences, valid JSON, the keys and the values, and `normalize_json` makes the same JSON count as one answer. I measured the v1 and the v2 runs with the same rules.

Result: the single test returned a valid JSON object with the right values. In the 15 runs all 15 answers are exactly the same JSON text:

```json
{
  "order_number": "#12345",
  "order_date": "March 15th",
  "delivery": "fast",
  "packaging": "damaged"
}
```

| Version | Unique answers (15 runs) | Consistency (same JSON = one answer) | Pass rate with the v2 rules | Failures |
|---|---|---|---|---|
| Extraction v1 | 6 | 53.3% | 0.0% | not valid JSON 15 |
| Extraction v2 | 1 | 100.0% | 100.0% | none |

- The pass rate went from 0.0% to 100.0%. The v1 failures (intro sentence, bold list, changed field names) are gone and the values are correct in all 15 runs. The v1 pass rate of 0% is partly by design, because v1 never asked for JSON.
- The lab expected that JSON parsing might still have issues. In my 15 runs there were no code fences, no extra text and no invalid JSON, so the prompt alone was enough for this input.
- Limits: this is the easiest case (short feedback, every value written in the text, exact keys and values in the prompt), with one input and one model. Because v2 is already at 100%, Chain-of-Thought in Step 10 cannot raise the consistency on this input, so for Step 10 and Step 12 I need a harder feedback text.

![Step 8, part 1: extraction v2 prompt and one test](proof_images/step8_part1.png)

![Step 8, part 2: failure rules and 15 runs added to the results table](proof_images/step8_part2.png)

![Step 8, part 3: extraction v1 against v2](proof_images/step8_part3.png)

Run: Steps 9 to 11 (v3 prompts: few-shot, Chain-of-Thought, structure). (What I changed.)

Result: (Consistency of v3 against v1 and v2.)

Run: Step 12 (task variations). (Which variations.)

Result: (What works, what needs tuning.)

Run: Step 13 (final evaluation, 15 runs each). (Setup.)

Result: (Final numbers.)

## 3. Final output
(Final v3 prompts and the comparison table, with the cost of all API calls.)

| Task | v1 | v2 | v3 | Improvement |
|---|---|---|---|---|
| Sentiment | | | | |
| Product description | | | | |
| Data extraction | | | | |

## 4. One failure or limitation
(One failure, limitation or unanswered question.)

## 5. One reusable rule for my next lab
(One rule.)
