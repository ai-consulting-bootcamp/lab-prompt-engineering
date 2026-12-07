# Lab Proof: Prompt Engineering Lab

## Entry point and linked artifacts
Workflow: simple v1 prompt → repeated runs (5, 10, 15) → failure analysis → v2 (clear format and constraints) → v3 (few-shot / Chain-of-Thought / structure) → task variations → final comparison.

- Notebook with all code and observations: [prompt_engineering_lab.ipynb](./prompt_engineering_lab.ipynb)
- Screenshots of each run: [proof_images/](./proof_images/)
- Saved results: [outputs/](./outputs/)

## 1. Lab goal and file changed
Goal: improve the three TechFlow Solutions chatbot prompts (sentiment analysis, product description, data extraction) by testing each prompt many times and fixing the failure patterns.
Files: `prompt_engineering_lab.ipynb` and the results in `outputs/`.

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

Run: Step 9 code cells in `prompt_engineering_lab.ipynb`. I added few-shot examples to the sentiment prompt as `sentiment_prompt_v3`. It keeps the v2 instruction (one of positive, negative, neutral, one lowercase word only) and adds 3 examples in the format `Message: "..."` and `Sentiment: label`, one for each label: positive ("Great quality, and the support team fixed my problem in minutes!"), negative ("The package arrived two weeks late and nobody answered my emails.") and neutral ("The mouse works. It arrived on Tuesday."). The prompt ends with the same test message as in v1 and v2, which is not one of the examples. I tested it once and then ran it 15 times with `run_n(sentiment_prompt_v3, 15)` (`gpt-4o-mini`, `temperature=0.7`, 16 API calls, 0 errors, a few cents at most). I added the runs to the `results` table as `version = "v3"` and saved them in [outputs/results_v3.csv](outputs/results_v3.csv). The function `sentiment_failures` marks a "wrong format" (anything other than the bare lowercase label) and a "wrong answer" (anything other than `positive`). I measured v1, v2 and v3 with the same rules.

Result: the single test returned `positive`, and in the 15 runs all 15 answers are `positive`.

| Version | Unique answers (15 runs) | Consistency | Pass rate (bare label, right answer) | Failures |
|---|---|---|---|---|
| Sentiment v1 | 9 | 20.0% | 0.0% | wrong format 15, wrong answer 15 |
| Sentiment v2 | 1 | 100.0% | 100.0% | none |
| Sentiment v3 | 1 | 100.0% | 100.0% | none |

- v3 reaches 100.0% consistency, far above v1 (20.0%) and above the 80% target, but it is not better than v2: both are at 100% on this message, so the few-shot examples brought no measurable gain here. v2 had already reached the maximum.
- The "wrong answer" count of 15 for v1 comes from my rule, which compares the whole text with the word `positive`. The v1 answers mean "positive", but they are sentences, so they do not match. It shows that v1 gave no usable label.
- One clearly positive message is the easiest case, so this test cannot show whether the examples help. They should matter more for hard messages (negative, neutral, mixed, sarcastic), which I test in Step 12.

![Step 9, part 1: few-shot prompt and one test](proof_images/step9_part1.png)

![Step 9, part 2: failure rules and 15 runs added to the results table](proof_images/step9_part2.png)

![Step 9, part 3: sentiment v1, v2 and v3](proof_images/step9_part3.png)

Run: Step 10 code cells in `prompt_engineering_lab.ipynb`. The original feedback text was too easy for Chain-of-Thought (CoT), because v2 already had 100% on it, so I wrote a harder text, `HARD_FEEDBACK`, with two orders: a keyboard (#12345, March 15th) and a mouse (#67890, March 18th). The delivery and packaging facts belong to different orders (the keyboard arrived fast and its box was fine, the mouse took almost three weeks and its box was crushed). I compared two prompts that use the same output structure (a JSON object with an `orders` list and the fields `order_number`, `order_date`, `delivery`, `packaging`): `extraction_prompt_hard_v2` (the v2 approach, no reasoning) and `extraction_prompt_v3` (CoT: the model lists the orders, quotes the words about delivery and packaging for each order, decides the values, and writes the final answer on a last line that starts with `FINAL JSON:`). I tested both once and then ran each 15 times with `run_n(prompt, 15)` (`gpt-4o-mini`, `temperature=0.7`, 32 API calls, 0 errors, a few cents at most). I added the runs to the `results` table under the task `extraction_hard` and saved them in [outputs/results_v2.csv](outputs/results_v2.csv) and [outputs/results_v3.csv](outputs/results_v3.csv). The function `hard_failures` parses the answer (for CoT only the part after `FINAL JSON:`) and compares it with the right answer.

Result: in the test, the CoT reasoning has 3 numbered steps. It lists both orders with their dates, quotes the words about delivery and packaging for each order, and then decides the values. The final JSON of both prompts is the right answer.

| Prompt | Unique answers (15 runs) | Consistency | Pass rate (valid JSON, right values) | Failures |
|---|---|---|---|---|
| Hard text, v2 style (no reasoning) | 1 | 100.0% | 100.0% | none |
| Hard text, v3 Chain-of-Thought | 1 | 100.0% | 100.0% | none |

- CoT reaches 100.0%, but so does the prompt without reasoning, so I found no gain from Chain-of-Thought on this text. Both give the same correct JSON in all 15 runs, so `gpt-4o-mini` matches each fact to the right order even without reasoning.
- CoT makes the answer much longer: the 15 CoT answers are 15 different texts of 86 to 136 words (the reasoning wording changes, the final JSON does not), while the v2 style answers are 15 identical one-line texts. This means more tokens, more time and more cost, and an extra `FINAL JSON:` parsing step.
- Limits: one text, one model, 15 runs. CoT may help with a harder text (a missing date, a vague phrase, three orders with mixed opinions), which I can try in Step 12. I compared CoT against the v2 approach, so I do not claim anything about the v1 prompt on this text.

![Step 10, part 1: the hard text, both prompts and one test each](proof_images/step10_part1.png)

![Step 10, part 2: failure rules and 30 runs added to the results table](proof_images/step10_part2.png)

![Step 10, part 3: v2 style against Chain-of-Thought and one reasoning example](proof_images/step10_part3.png)

Run: Step 11 code cells in `prompt_engineering_lab.ipynb`. I combined few-shot examples with the structured format in `product_prompt_v3`. It keeps the v2 rules (headline of at most 8 words, description of exactly 2 sentences, 3 bullets, 50 to 70 words, plain text, no invented specs) and adds two worked examples in the exact output format: a bamboo desk organizer ($14.99) and a ceramic coffee mug (350 ml, $12.99), with 47 and 46 words (counting the labels, so below the 50-word minimum; I noticed this only after the review). The examples use only the facts given. The test product comes last (wireless mouse, $29.99). I tested it once and then ran it 15 times with `run_n(product_prompt_v3, 15)` (`gpt-4o-mini`, `temperature=0.7`, 16 API calls, 0 errors, a few cents at most). I added the runs to the `results` table as `version = "v3"` and saved them in [outputs/results_v3.csv](outputs/results_v3.csv). The function `product_v3_failures` is stricter than the Step 7 rules: it also checks that the headline has at most 8 words and that the description has exactly 2 sentences. I measured v1, v2 and v3 with the same rules.

Result: the single test returned 49 words in the requested structure.

| Version | Unique texts | Length in words | Pass rate | Failures (15 runs) |
|---|---|---|---|---|
| Product v1 | 15 of 15 | 257 to 335 | 0.0% | outside 50-70 words 15, wrong structure 15, bold markers 15, invented specs 15 |
| Product v2 | 15 of 15 | 48 to 60 | 86.7% (13 of 15) | outside 50-70 words 2 |
| Product v3 | 15 of 15 | 45 to 51 | 46.7% (7 of 15) | outside 50-70 words 8 |

- Compared with v1, v3 is much better (pass rate 0.0% to 46.7%), and structure, headline length, sentence count, bold markers and invented specs failed in 0 of 15 runs.
- Compared with v2, v3 is worse: 46.7% against 86.7%. The only failure is the length, and all 8 failures are too short (45 to 49 words), and the examples have only 47 and 46 words themselves. The stricter rules did not change the v2 result (still 86.7%).
- My guess about the cause: the examples themselves have only 47 and 46 words (counting the labels), so they are below the 50-word minimum of my own rule, and the model wrote texts of about the same length. The length range of 45 to 51 words lies just around the minimum of 50, so a few words decide pass or fail. I noticed this only after the review; the revision (v3b) points the same way, but it changed the examples and the length rule together, so it is not a clean test.
- All 15 texts are different, and the texts still contain soft claims that are not in the prompt ("Ergonomic design for comfortable use", "Compatible with various devices"), which my invented-specs check does not catch. This is one product and one model, and the 50-word minimum is a rule I chose.

![Step 11, part 1: few-shot prompt and one test](proof_images/step11_part1.png)

![Step 11, part 2: stricter failure rules and 15 runs added to the results table](proof_images/step11_part2.png)

![Step 11, part 3: product v1, v2 and v3](proof_images/step11_part3.png)

Run (revision after the review): I added the revised prompt `product_prompt_v3b` below the first Step 11 test and kept the first attempt as it was. The examples now have 59 and 63 words (the middle of the 50 to 70 range) and the length rule is firmer: "55 to 65 words in total, count every word including the labels, never fewer than 55". The structure rules are the same as in v3. I tested it once and then 15 times with `run_n(product_prompt_v3b, 15)` (`gpt-4o-mini`, `temperature=0.7`, 16 API calls, 0 errors) and saved the runs in [outputs/results_v3b.csv](outputs/results_v3b.csv). I measured v1, v2, v3 and v3b with the same rules (`product_v3_failures`).

Result (revision):

| Version | Unique texts | Length in words | Pass rate | Failures (15 runs) |
|---|---|---|---|---|
| Product v1 | 15 of 15 | 257 to 335 | 0.0% | outside 50-70 words 15, wrong structure 15, bold markers 15, invented specs 15 |
| Product v2 | 15 of 15 | 48 to 60 | 86.7% (13 of 15) | outside 50-70 words 2 |
| Product v3 | 15 of 15 | 45 to 51 | 46.7% (7 of 15) | outside 50-70 words 8 |
| Product v3b | 15 of 15 | 48 to 61 | 93.3% (14 of 15) | outside 50-70 words 1 |

- The pass rate went from 46.7% (v3) to 93.3% (v3b); the only failure is one text with 48 words. Structure, headline, sentences, bold markers and invented specs failed in 0 of 15 runs.
- I changed the examples and the length rule together, so I cannot say which change helped more. I tested v3b on the wireless mouse only.

![Step 11 revision, part 4: revised prompt v3b and one test](proof_images/step11_part4.png)

![Step 11 revision, part 5: v3b failure rules and 15 runs saved](proof_images/step11_part5.png)

![Step 11 revision, part 6: product v1, v2, v3 and v3b](proof_images/step11_part6.png)

Run: Step 12 code cells in `prompt_engineering_lab.ipynb`. I tested my best prompts on variations of all three tasks, 10 runs for every prompt and case (200 API calls, 0 errors, `gpt-4o-mini`, `temperature=0.7`, a few cents at most). The first cell copies the prompts and the failure rules of Steps 6 to 11 (definitions only, no API calls). The runs are in the `results` table as the tasks `sentiment_var`, `product_var` and `extraction_var` (with a new `case` column) and saved in [outputs/results_v2.csv](outputs/results_v2.csv) and [outputs/results_v3.csv](outputs/results_v3.csv).
- Sentiment (v2 and v3 prompts): four messages, a negative one, a neutral one, a sarcastic one ("Oh great, another update that breaks everything. Thanks a lot.") and a mixed one ("Great design, but the battery died after one week."). The right labels are my own choice, and the mixed message has no single right label, so for it I only check the format.
- Product description (v2 and v3 prompts): three other products, a stainless steel water bottle (750 ml, $24.50), noise-cancelling headphones ($199.00) and a yoga mat ($35.00), with the same rules as in Step 11.
- Data extraction (plain structured prompt and Chain-of-Thought prompt): three texts, a date written as "last week", three orders with mixed delivery and packaging, and a text with no packaging information (the right value is `unknown`).

Result:

| Task and case | v2 / plain | v3 / Chain-of-Thought |
|---|---|---|
| Sentiment: negative | 100% (10 of 10 negative) | 100% (10 of 10 negative) |
| Sentiment: neutral | 100% (10 of 10 neutral) | 100% (10 of 10 neutral) |
| Sentiment: sarcastic | 100% (10 of 10 negative) | 100% (10 of 10 negative) |
| Sentiment: mixed (format only) | 100%, but negative 7 and neutral 3 | 100%, negative 10 |
| Extraction: date "last week" | 100% | 100% |
| Extraction: three orders | 100% | 100% |
| Extraction: no packaging info | 100% | 100% |
| Product: water bottle | 0.0% (wrong structure 10) | 40.0% (outside 50-70 words 6) |
| Product: headphones | 50.0% (wrong structure 4, not 2 sentences 1) | 0.0% (outside 50-70 words 10) |
| Product: yoga mat | 20.0% (wrong structure 8) | 0.0% (outside 50-70 words 10) |

- Sentiment works on all variations, also on the sarcastic message. The few-shot examples (v3) did not matter on clear messages, but on the mixed message v2 split (7 negative, 3 neutral) and v3 gave "negative" in all 10 runs. "Negative" is one defensible label for it, not the only one.
- Extraction works on all variations with the plain structured prompt, so Chain-of-Thought brought no measurable gain here either, and it makes the answer much longer.
- Product description needs tuning, and the two prompts fail in opposite ways. I read the saved outputs: v2 has the right length (50 to 67 words in all 30 runs) but often drops the labels `Headline:` and `Description:` on the new products (all failing outputs still have 3 bullets). v3 has the right structure in all 30 runs but the text is too short (40 to 55 words). On the wireless mouse v2 had 86.7%, and that did not carry over to the other products. None of the 60 outputs has more than 70 words and my invented-specs check found nothing, but the outputs still contain soft claims that are not in the prompt (for example "Keeps beverages cold for hours"), which the check does not catch.
- Next idea for the product prompt, not tested: keep the v3 examples with labels and fix the length (longer examples or a clearer minimum).
- Limits: 10 runs per case, one model, a few variations, and the right answers are my own choice.

![Step 12, part 1: setup cell, prompts and rules loaded](proof_images/step12_part1.png)

![Step 12, part 2: sentiment variations](proof_images/step12_part2.png)

![Step 12, part 3: product variations](proof_images/step12_part3.png)

![Step 12, part 4: extraction variations](proof_images/step12_part4.png)

![Step 12, part 5: summary table, failures and sentiment answers](proof_images/step12_part5.png)

Run: Step 13 code cells in `prompt_engineering_lab.ipynb`. I ran the final v3 prompts 15 times each on the same inputs as before (`run_n(prompt, 15)`, `gpt-4o-mini`, `temperature=0.7`, 60 API calls, 0 errors): sentiment v3 (Step 9), product description v3 (Step 11) and the Chain-of-Thought extraction prompt v3 (Step 10, on the harder text with two orders). I also ran the extraction prompt v1 on the same harder text, so that all three extraction versions are measured on the same text. The runs are saved in [outputs/results_final.csv](outputs/results_final.csv). I measured every version of a task with the same rules (`failures_for`): valid format and the right answer, and for the product description the length, structure, headline, sentences, bold markers and invented specs. Then I printed the pass rate, the consistency and the failures of the final runs, checked each task against the target of more than 80% across 15 runs, and added the average pass rate on the variations of Step 12.

Result:

| Task | v1 | v2 | v3 | v3 final run | Improvement v1 to final (points) |
|---|---|---|---|---|---|
| Sentiment | 0.0% | 100.0% | 100.0% | 100.0% | +100.0 |
| Product description | 0.0% | 86.7% | 46.7% | 20.0% | +20.0 |
| Extraction (harder text) | 0.0% | 100.0% | 100.0% | 100.0% | +100.0 |

(Pass rate over 15 runs: valid format and right answer.)

| Task | Consistency v1 | v2 | v3 | v3 final run |
|---|---|---|---|---|
| Sentiment | 20.0% | 100.0% | 100.0% | 100.0% |
| Extraction (harder text) | 20.0% | 100.0% | 100.0% | 100.0% |

(For the product description the consistency is not meaningful, because every text differs, so I use the pass rate.)

- Sentiment and extraction reach more than 80% (100.0% in the final run). The product description does not: 20.0% (3 of 15), and the only failure is the length (12 of 15 texts have fewer than 50 words, range 38 to 52).
- The same prompt `product_prompt_v3` scored 46.7% in Step 11 and 20.0% here, so the result moved by about 27 points between two 15-run tests (average 33.3%). The texts end just below the minimum of 50 words, so a few words decide pass or fail. The 86.7% of the product v2 prompt was measured once.
- Extraction v1 on the harder text has a pass rate of 0.0%: all 15 answers are not valid JSON (13 different texts, mostly nested Markdown lists).
- On the variations of Step 12 the average pass rate was 100% for sentiment and extraction and 23.3% (v2) and 13.3% (v3) for the product description.

![Step 13, part 1: setup cell, saved runs loaded](proof_images/step13_part1.png)

![Step 13, part 2: final runs saved](proof_images/step13_part2.png)

![Step 13, part 3: pass rate, consistency and failures of the final runs](proof_images/step13_part3.png)

![Step 13, part 4: target check and average pass rate on the variations](proof_images/step13_part4.png)

Run (revision after the review): I ran the revised product prompt `product_prompt_v3b` 15 more times as the final run (`v3b_final`, 15 API calls, 0 errors) and added the rows to [outputs/results_final.csv](outputs/results_final.csv); the earlier final runs were not repeated and their numbers did not change. I extended the report with the columns v3b and v3b final run, and the final prompt of the product description is now v3b.

Result (revision):

| Task | v1 | v2 | v3 | v3 final run | v3b (revised) | v3b final run | Final prompt | Improvement v1 to final (points) |
|---|---|---|---|---|---|---|---|---|
| Sentiment | 0.0% | 100.0% | 100.0% | 100.0% | not tested | not tested | v3 | +100.0 |
| Product description | 0.0% | 86.7% | 46.7% | 20.0% | 93.3% | 93.3% | v3b | +93.3 |
| Extraction (harder text) | 0.0% | 100.0% | 100.0% | 100.0% | not tested | not tested | v3 | +100.0 |

- The product description with v3b: 93.3% (14 of 15) in the final run, and 93.3% in the first test of Step 11 (48 to 61 words in both). The only failure in each run is one text with 48 words. All three tasks now reach more than 80% on the 15-run inputs.
- I did not test v3b on the 3 other products of Step 12, so it is confirmed only on the wireless mouse.

![Step 13, part 5: v3b final run saved](proof_images/step13_part5.png)

![Step 13, part 6: comparison report with v3b](proof_images/step13_part6.png)

![Step 13, part 7: target check with v3b](proof_images/step13_part7.png)

## 3. Final output
The three final prompts are in the notebook: the few-shot sentiment prompt (Step 9, `sentiment_prompt_v3`), the Chain-of-Thought extraction prompt (Step 10, `extraction_prompt_v3`) and the revised few-shot product description prompt (Step 11, `product_prompt_v3b`, added after the review). The final 15-run test of Step 13 gave:

| Task | v1 | v2 | v3 | v3 final run | v3b (revised) | v3b final run | Final prompt | Improvement v1 to final (points) |
|---|---|---|---|---|---|---|---|---|
| Sentiment | 0.0% | 100.0% | 100.0% | 100.0% | not tested | not tested | v3 | +100.0 |
| Product description | 0.0% | 86.7% | 46.7% | 20.0% | 93.3% | 93.3% | v3b | +93.3 |
| Extraction (harder text) | 0.0% | 100.0% | 100.0% | 100.0% | not tested | not tested | v3 | +100.0 |

(Pass rate over 15 runs, valid format and right answer; the consistency of sentiment and extraction went from 20.0% to 100.0%.)

One final output of each task:
- Sentiment (message "I love this product! It's exactly what I needed."): `positive`, the same word in 15 of 15 runs. In v1 the answer was a sentence such as "The customer message can be classified as **positive feedback** or **customer satisfaction**."
- Extraction (the feedback with two orders): the line after `FINAL JSON:` is the same in 15 of 15 runs: `{"orders": [{"order_number": "#12345", "order_date": "March 15th", "delivery": "fast", "packaging": "intact"}, {"order_number": "#67890", "order_date": "March 18th", "delivery": "slow", "packaging": "damaged"}]}`
- Product description (one of the 14 of 15 texts of the v3b final run that pass the rules):

```text
Headline: Navigate with Ease and Style
Description: Experience seamless control with this wireless mouse, designed for comfort and precision in your daily tasks. At $29.99, it combines functionality with a sleek design, making it a perfect addition to your workspace.
Features:
- Ergonomic design for comfortable use
- Convenient wireless connectivity
- Compatible with various devices
```

All results are in [outputs/](./outputs/): `results_v1.csv`, `results_v2.csv`, `results_v3.csv`, `results_v3b.csv` and `results_final.csv`. Cost: about 496 API calls in total (my count of the calls in each step, plus 31 for the v3b revision), all with `gpt-4o-mini`. I did not check the bill, and each step above notes a few cents at most.

## 4. One failure or limitation
Limitation: the revised product prompt v3b is confirmed on one product only. The first product prompt (v3) did not reach the target: 46.7% in Step 11 and 20.0% in the final run, because 8 and 12 of 15 texts had fewer than 50 words, and the examples themselves had only 47 and 46 words (below the minimum), so the model copied their length. After the review I made the examples longer (59 and 63 words, inside the range) and the length rule firmer ("55 to 65 words, never fewer than 55"), and v3b scored 93.3% (14 of 15) in both 15-run tests on the wireless mouse; the only failure each time is one text with 48 words. I changed both things together, so I do not know which one helped more. I did not test v3b on the 3 other products of Step 12, where v2 and v3 had an average pass rate of 23.3% and 13.3%, so it may still fail on other products. Other limits: one input per task for the 15-run tests, one model, `temperature=0.7`, and the right answers and the 50-word minimum are my own choice. Chain-of-Thought gave no measurable gain on any text I tried.

## 5. One reusable rule for my next lab
Before I call a prompt "final", I run the same prompt a second time and I test it on other inputs, because one 15-run score can look good and not hold (product v2: 86.7% on the mouse, but 23.3% on three other products; product v3: 46.7% and then 20.0%). When a prompt fails on length, I make the examples match the target length and write the minimum as a firm number: that moved the product prompt from 46.7% to 93.3%.

I also save every run to a CSV right away and write the failure rules before I run the test, so that I can measure all versions with the same rules and never pay twice for the same run.
