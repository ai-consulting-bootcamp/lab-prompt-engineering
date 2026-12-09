# Week 2, Day 1 — Prompt Engineering Lab

## What I tested

I tested three tasks for TechFlow’s customer service chatbot: classifying sentiment, writing product descriptions, and extracting information from feedback. V1 used simple instructions. V2 specified the output I wanted. V3 added worked examples for sentiment and product copy and asked the model to check what each detail referred to before returning the extraction. The code and outputs are in [my notebook](AlexDragon_prompt_engineering_lab.ipynb).

## What I saw in the baseline

| Task | Observation | Why it mattered |
|---|---|---|
| Sentiment | In the original 10-run batch, all 10 recognized positive feedback. Nine offered a second label and none returned just `positive`. V2 returned exactly `positive` in its first test. | I could understand every answer, but a spreadsheet needed one predictable label. |
| Product description | All 15 descriptions kept the $29.99 price. They used seven product names. One description specified two AA batteries and another specified AAA batteries. Even two listings called SwiftClick made different battery-life claims. | As an Etsy seller, I’d want the model to leave out a specification I couldn’t verify. |
| Data extraction | All 15 captured March 15th, fast delivery, and damaged packaging. Four called `#12345` an item and 11 called it an order. | ChatGPT and I initially interpreted the four item labels as errors. Rereading “I ordered item #12345” changed my scoring. With only an item identifier supplied, the requested `order_number` field should be `null`. |

## Why I tried varied inputs

After V2 returned one word for an obviously positive review, I wanted to know what examples would add when a message was harder to classify. For product copy, I already had a reason to experiment: V2 left out the battery details but still promised “exceptional precision and comfort.” I moved ahead to Part 5 to test these questions.

I ran five inputs per task through both V2 and V3. That gave me **15 paired cases and 30 displayed replies**. The notebook reused one saved reply and made 29 new calls.

| Task | What the comparison showed |
|---|---|
| Sentiment | V2 and V3 agreed on 4/5 cases. For “Thanks for your help today. I don't need anything further.” V2 returned `neutral` and V3 returned `positive`, matching my intended label. Both returned `negative` for a customer who said the replacement worked perfectly. I’d ask the client how a resolved complaint should be scored. |
| Product description | Both kept the price in 5/5 cases. When I supplied “requires one AA battery, sold separately,” V3 included it and V2 omitted it. With no specifications supplied, V3 still described the mouse as compact. Examples helped with one factual detail while leaving another problem to catch. |
| Data extraction | My check required raw JSON and an exact order identifier wherever one was supplied. V2 passed 4/5 and V3 passed 0/5. Both selected the correct number when the input included an order and an item. V3 wrapped four replies in Markdown code fences and dropped the `#` twice. Those errors matter when another program reads the reply. |

## How I checked my own reporting

I knew something was off when I saw ten replies under each of three headings and a total of zero. I had renamed the summary dictionary `results_15`, but the loop still used `range(1, 11)` and appended to `results_10`. Python printed the 30 replies it generated and then counted the empty dictionary. The copied cell also replaced my earlier ten-run lists.

I recovered 15 product descriptions from `product_replies`. ChatGPT suggested a loop across all three tasks, which was more complicated than what I needed and generated fresh sentiment and extraction replies. Once I clarified that I wanted to *read* the extractions, we printed the 15 saved entries from `results_15["Data extraction"]` with run numbers. That review made zero API calls.

**Rule for my next lab:** Before I rerun anything, I’ll check the loop bounds, where the replies were saved, and what the summary counted. If I only need to review results, I’ll display the saved replies for that task.

## My consultant takeaway

When I first read the replies, I didn’t see much that needed fixing. All ten sentiment replies recognized the message as positive, and the extraction results looked almost identical to me. ChatGPT pointed out differences I’d overlooked. When I went back through the replies, I could see why some of those differences mattered.

For sentiment, “positive feedback” and “customer satisfaction” both made sense to me as a reader, but I wanted one label I could put in a spreadsheet. The battery claims were easier to judge from my Etsy experience. Before publishing a listing, I’d need to know what batteries the mouse actually takes. For extraction, checking the customer’s exact words changed my judgment about which replies were right.

What I’d do differently with a client is start by asking, **“What will you do with this answer?”** That gives me a reason to care about a particular difference. I’d refine a prompt when I can point to something that affects the customer, the spreadsheet, or the next step in the workflow.

## Step 13 repeated-input evaluation

The notebook records the 45-reply V1 baseline and the 30-reply paired comparison. Each varied input ran once per version. The final V3 consistency scores across 15 repetitions of each original input are still pending. The [evaluation script](step13.py) fills this section when that run is complete.
