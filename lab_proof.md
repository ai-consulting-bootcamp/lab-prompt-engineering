When you inspect the 5 runs for vague/initial (v1) prompts—especially Task 3 (Data Extraction)—you will typically see these exact failure patterns to document for your checkpoint:
• Format Inconsistency:
	• Run 1 might use bullet points (- Item: #12345).
	• Run 2 might use bold labels (**Order Number:** 12345).
	• Run 3 might write a full paragraph sentence instead of a list.
	• Why this breaks apps: Your code cannot reliably parse the output if the structure changes on every run.
• Key/Label Naming Variations:
	• One run calls it "Item Number", the next calls it "Order ID", and another calls it "Product #".
	• One run includes the # symbol (#12345), while another strips it (12345).
• Content & Granularity Drift:
	• Some runs extract 4 fields (Item, Date, Delivery, Packaging), while another run adds a 5th field like "Overall Sentiment: Mixed" even though you didn't ask for it.
	• Conversational filler appears randomly (e.g., "Here is the extracted information:" at the top of Run 2, but not Run 1).

    ==================================================
TESTING: Task 1 (Classification/Summary)
==================================================

--- Run 1 ---
The sentiment of the review can be classified as neutral. The reviewer expresses a lack of strong positive or negative feelings, indicating that the food was average while mentioning a positive aspect about the waiter.

--- Run 2 ---
The sentiment of the review is neutral. The reviewer expresses a mild opinion about the food being "okay" and "nothing special," while also mentioning a positive aspect about the waiter being friendly. Overall, the review does not convey strong positive or negative feelings.

--- Run 3 ---
The sentiment of the review can be classified as neutral. The reviewer expresses a mixed opinion, stating that the food was "okay" and "nothing special," which indicates a lack of strong positive or negative feelings. However, the mention of the waiter being "friendly" adds a slight positive note, but overall, the sentiment leans towards neutral.

--- Run 4 ---
The sentiment of the review can be classified as neutral. The reviewer expresses a mild opinion about the food being "okay" and "nothing special," while also noting a positive aspect regarding the waiter's friendliness. Overall, the mixed feelings indicate a neutral sentiment.

--- Run 5 ---
The sentiment of this review can be classified as neutral. The reviewer expresses a lack of enthusiasm about the food, describing it as "okay" and "nothing special," while noting a positive aspect about the waiter being friendly. Overall, the mixed feelings result in a neutral sentiment.

==================================================
TESTING: Task 2 (Generation/Explanation)
==================================================

--- Run 1 ---
APIs, or Application Programming Interfaces, are sets of rules that allow different software applications to communicate with each other, enabling them to share data and functionality. Think of an API like a waiter in a restaurant: you tell the waiter what you want, and they bring it to you from the kitchen, allowing you to access a service without needing to know how it works behind the scenes.

--- Run 2 ---
APIs, or Application Programming Interfaces, are sets of rules that allow different software applications to communicate with each other. They enable developers to access specific features or data from a service, like retrieving weather information from a weather service, without needing to understand the underlying code.

--- Run 3 ---
APIs, or Application Programming Interfaces, are sets of rules that allow different software applications to communicate with each other. They enable developers to access specific features or data from a service without needing to understand its internal workings.

--- Run 4 ---
APIs, or Application Programming Interfaces, are sets of rules and protocols that allow different software applications to communicate with each other. They enable developers to access specific functionalities or data from other services, making it easier to integrate and build applications without having to start from scratch.

--- Run 5 ---
APIs, or Application Programming Interfaces, are sets of rules and protocols that allow different software applications to communicate with each other. They enable developers to access specific features or data from a service, like retrieving weather information or sending messages, without needing to understand the underlying code of that service.

==================================================
TESTING: Task 3 (Data Extraction)
==================================================

--- Run 1 ---
Here are the key points extracted from the customer feedback:

- **Order Number**: #12345
- **Order Date**: March 15th
- **Delivery Speed**: Fast
- **Issue**: Packaging was damaged

--- Run 2 ---
Customer Feedback Summary:

- **Order Number**: #12345
- **Order Date**: March 15th
- **Delivery Speed**: Fast
- **Packaging Condition**: Damaged

--- Run 3 ---
Here are the key pieces of information extracted from the customer feedback:

- **Order Number:** #12345
- **Order Date:** March 15th
- **Delivery Speed:** Fast
- **Issue:** Damaged packaging

--- Run 4 ---
Here is the extracted information from the customer feedback:

- **Order Item Number:** 12345
- **Order Date:** March 15th
- **Delivery Experience:** Fast
- **Packaging Condition:** Damaged

--- Run 5 ---
Here are the extracted pieces of information from the customer feedback:

- **Order Number:** 12345
- **Order Date:** March 15th
- **Delivery Speed:** Fast
- **Packaging Condition:** Damaged

==================================================
CONSISTENCY SUMMARY
==================================================
Task 1 (Classification/Summary): 5 unique outputs out of 5 runs
Task 2 (Generation/Explanation): 5 unique outputs out of 5 runs
Task 3 (Data Extraction): 5 unique outputs out of 5 runs


## New Patterns Emerge at 10 Runs (For Your Lab Notes)

Running 10 iterations exposes "edge-case" behaviors that often stay hidden in a small 5-run sample:
• Lower Exact-Match Rate: While 5 runs might happen to give you 2 or 3 identical outputs by luck, doubling to 10 runs almost always drops your consistency score—proving that a prompt passing 4 out of 5 times is not production-ready (an 80% success rate means 1 in 5 users gets a broken response).
• Formatting Outliers Appear: Across 10 runs, you are much more likely to hit a low-probability token path—such as the model suddenly wrapping the answer in a Markdown table, adding an unrequested introductory greeting ("Sure! Here is..."), or adding a closing summary sentence.
• Boundary & Length Drift: In tasks with constraints (like "in 2 sentences"), 5 runs might follow the rule, while runs 7 or 9 might accidentally slip into 3 sentences or combine two ideas with a semicolon.
• Inconsistent Data Types (Task 3): Over 10 runs, dates and IDs drift more noticeably—for example, "March 15th" vs. "March 15" vs. "03/15", or "fast" vs. "Fast" (capitalization shifts that break strict code checks).
==================================================
RUNNING 10 ITERATIONS: Task 1
==================================================
[Run 1/10] Length: 285 chars | First line: The sentiment of the review is neutral. The reviewer describ...
[Run 2/10] Length: 286 chars | First line: The sentiment of the review is neutral. The reviewer express...
[Run 3/10] Length: 274 chars | First line: The sentiment of the review can be classified as neutral. Th...
[Run 4/10] Length: 238 chars | First line: The sentiment of the review is neutral. The reviewer express...
[Run 5/10] Length: 266 chars | First line: The sentiment of the review is neutral. The reviewer express...
[Run 6/10] Length: 251 chars | First line: The sentiment of the review is neutral. The reviewer express...
[Run 7/10] Length: 320 chars | First line: The sentiment of the review can be classified as neutral. Th...
[Run 8/10] Length: 280 chars | First line: The sentiment of the review is neutral. The reviewer express...
[Run 9/10] Length: 200 chars | First line: The sentiment of the review is neutral. The reviewer express...
[Run 10/10] Length: 289 chars | First line: The sentiment of this review can be classified as neutral. T...

==================================================
RUNNING 10 ITERATIONS: Task 2
==================================================
[Run 1/10] Length: 307 chars | First line: An API, or Application Programming Interface, is a set of ru...
[Run 2/10] Length: 289 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 3/10] Length: 293 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 4/10] Length: 347 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 5/10] Length: 283 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 6/10] Length: 342 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 7/10] Length: 292 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 8/10] Length: 348 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 9/10] Length: 300 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...
[Run 10/10] Length: 317 chars | First line: APIs, or Application Programming Interfaces, are sets of rul...

==================================================
RUNNING 10 ITERATIONS: Task 3
==================================================
[Run 1/10] Length: 185 chars | First line: Here is the extracted information from the customer feedback...
[Run 2/10] Length: 181 chars | First line: Here is the extracted information from the customer feedback...
[Run 3/10] Length: 180 chars | First line: Here are the key details extracted from the customer feedbac...
[Run 4/10] Length: 185 chars | First line: Here is the extracted information from the customer feedback...
[Run 5/10] Length: 158 chars | First line: Here is the extracted information from the customer feedback...
[Run 6/10] Length: 180 chars | First line: Here is the extracted information from the customer feedback...
[Run 7/10] Length: 180 chars | First line: Here is the extracted information from the customer feedback...
[Run 8/10] Length: 195 chars | First line: Here are the key pieces of information extracted from the cu...
[Run 9/10] Length: 179 chars | First line: Here’s the extracted information from the customer feedback:...
[Run 10/10] Length: 179 chars | First line: Here is the extracted information from the customer feedback...

==================================================
CONSISTENCY COMPARISON: 5 RUNS vs. 10 RUNS
==================================================

Task 1:
  - Unique exact outputs (First 5 runs): 5/5
  - Unique exact outputs (All 10 runs):  10/10
  - Responses using bullet/list formatting: 0/10

Task 2:
  - Unique exact outputs (First 5 runs): 5/5
  - Unique exact outputs (All 10 runs):  10/10
  - Responses using bullet/list formatting: 0/10

Task 3:
  - Unique exact outputs (First 5 runs): 5/5
  - Unique exact outputs (All 10 runs):  10/10
  - Responses using bullet/list formatting: 10/10

  ##For 15-Run Stress Test & Automated Analysis

Comprehensive Failure Analysis Table (Checkpoint Deliverable)

You can copy and paste this structured failure analysis template directly into your lab report or notebook, filling in your exact numbers from the script output above:

									
					

					

• Value Formatting: Alternates between #12345 and 12345, or adds unrequested fields like Sentiment
• Conversational Filler: Randomly adds "Here is the extracted data:"
## Failure Categories (Key Takeaways)
1. Structural / Syntax Failures (Breaks Code Parsers):
	• The model switches between Markdown bullets, bold text, and plain paragraphs because no output format (e.g., JSON or XML) was enforced.
2. Schema & Naming Drift (Breaks Database Mapping):
	• Even when extracting the exact same facts, field labels change across runs (Item Number vs. Order ID), making automated key lookups impossible.
3. Constraint & Boundary Violations:
	• Over 15 runs, soft constraints (like "in 2 sentences") fail roughly 10%–20% of the time due to sampling randomness (temperature > 0).
4. Unrequested Conversational Filler:
	• Chat-tuned models default to polite helper behavior ("Sure! Here is the information..."), polluting raw data outputs unless explicitly told to output only the requested result.

    Running 15 iterations for: Task 1: Sentiment Classification...
  Run 01/15 complete (298 chars)
  Run 02/15 complete (202 chars)
  Run 03/15 complete (232 chars)
  Run 04/15 complete (265 chars)
  Run 05/15 complete (248 chars)
  Run 06/15 complete (309 chars)
  Run 07/15 complete (326 chars)
  Run 08/15 complete (308 chars)
  Run 09/15 complete (289 chars)
  Run 10/15 complete (206 chars)
  Run 11/15 complete (252 chars)
  Run 12/15 complete (285 chars)
  Run 13/15 complete (259 chars)
  Run 14/15 complete (244 chars)
  Run 15/15 complete (321 chars)

Running 15 iterations for: Task 2: Concept Explanation...
  Run 01/15 complete (333 chars)
  Run 02/15 complete (297 chars)
  Run 03/15 complete (290 chars)
  Run 04/15 complete (289 chars)
  Run 05/15 complete (385 chars)
  Run 06/15 complete (364 chars)
  Run 07/15 complete (301 chars)
  Run 08/15 complete (301 chars)
  Run 09/15 complete (289 chars)
  Run 10/15 complete (333 chars)
  Run 11/15 complete (277 chars)
  Run 12/15 complete (279 chars)
  Run 13/15 complete (302 chars)
  Run 14/15 complete (309 chars)
  Run 15/15 complete (291 chars)

Running 15 iterations for: Task 3: Data Extraction...
  Run 01/15 complete (175 chars)
  Run 02/15 complete (180 chars)
  Run 03/15 complete (180 chars)
  Run 04/15 complete (189 chars)
  Run 05/15 complete (164 chars)
  Run 06/15 complete (112 chars)
  Run 07/15 complete (195 chars)
  Run 08/15 complete (180 chars)
  Run 09/15 complete (112 chars)
  Run 10/15 complete (117 chars)
  Run 11/15 complete (117 chars)
  Run 12/15 complete (180 chars)
  Run 13/15 complete (177 chars)
  Run 14/15 complete (180 chars)
  Run 15/15 complete (170 chars)

===========================================================================
Prompt Task                      | Unique (15) | Top Match % | 5->15 Drift
===========================================================================
Task 1: Sentiment Classification | 15/15       |    6.7%     | 5/5 -> 15/15
Task 2: Concept Explanation      | 15/15       |    6.7%     | 5/5 -> 15/15
Task 3: Data Extraction          | 12/15       |   20.0%     | 5/5 -> 12/15

### Part 3: Iteration 1 - Rewriting Simple Prompts


Failure Pattern in v1	How v2 Fixes It
Label Drift ("Neutral", "Mixed", "Slightly positive")	Closed Enum List: Forces the model to pick from 4 exact words (Positive, Negative, Neutral, Mixed), removing ambiguity for reviews with both pros and cons.
Conversational Filler ("The sentiment of this review is...")	Negative Constraints: Explicitly forbids explanations, punctuation, and extra words.
Random Wording Changes	temperature=0 + Single-Word Output: Eliminates sampling randomness so the model outputs Mixed 15 out of 15 times (100% consistency).
Running 15 iterations of Sentiment Prompt v2...
Run 01: 'Mixed'
Run 02: 'Mixed'
Run 03: 'Mixed'
Run 04: 'Mixed'
Run 05: 'Mixed'
Run 06: 'Mixed'
Run 07: 'Mixed'
Run 08: 'Mixed'
Run 09: 'Mixed'
Run 10: 'Mixed'
Run 11: 'Mixed'
Run 12: 'Mixed'
Run 13: 'Mixed'
Run 14: 'Mixed'
Run 15: 'Mixed'

=============================================
Top Output: 'Mixed'
Unique Outputs: 1/15
Consistency Score: 100.0%
=============================================