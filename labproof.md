# Prompt Engineering Lab - Proof

Notebook: [prompt_engineering_lab.ipynb](prompt_engineering_lab.ipynb)

## 1. Goal and artifact
Goal: make three chatbot prompts (sentiment, product description, data extraction) give consistent answers.
Artifact I changed: prompt_engineering_lab.ipynb (prompts v1, v2, v3).

## 2. One run and its evidence
Input: "thank you for the fast delivery loved it"
Run: sentiment prompt v1, 15 runs.
Evidence: only 40% of answers matched the most common one. There were 10 different answers. Every answer was a full sentence, for example "The sentiment of the message is positive. The sender expresses gratitude for the fast delivery..."

## 3. Final output
After testing 15 times each, v3 reached 100% on sentiment, product description and data extraction. v1 scored 40%, 0% and 0%. v2 already scored 100% on all three.

Example v3 output for the extraction prompt:

```json
{
  "order_number": "99812",
  "order_date": "2 April",
  "delivery_feedback": "Wrong size",
  "packaging_feedback": "The box was perfect"
}
```

## 4. One failure or limitation
The extraction prompt put "Wrong size" into delivery_feedback. A wrong size is a product problem, not a delivery problem, and my JSON format has no field for it. Also, in the T-shirt test one description had 39 words, under my 40-word rule. My checker accepts 35 to 70 words, so it counted as a pass.

## 5. Reusable rule
Change one thing at a time, and run each prompt 15 times before judging it.
