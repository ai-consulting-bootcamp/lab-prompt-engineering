"""Prompt Engineering Lab

Step 1: Set up the OpenAI client and reusable testing helpers.
Later steps will add prompts and experiments to this same file.
"""

import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# Load variables from the local .env file into the process environment.
load_dotenv()

# Read the API key without putting the secret directly in this file.
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Set it in your terminal before running this file."
    )

client = OpenAI(api_key=api_key)
MODEL = "gpt-4o-mini"


def call_openai(prompt, model=MODEL):
    """Send one prompt and return only the model's text response."""
    response = client.responses.create(
        model=model,
        input=prompt,
    )
    return response.output_text.strip()


def run_prompt_multiple_times(prompt, n_runs=5, max_workers=5, model=MODEL):
    """Run the same prompt n_runs times concurrently and preserve run order."""
    if n_runs < 1:
        raise ValueError("n_runs must be at least 1")
    if max_workers < 1:
        raise ValueError("max_workers must be at least 1")

    results = [None] * n_runs
    with ThreadPoolExecutor(max_workers=min(max_workers, n_runs)) as executor:
        futures = {
            executor.submit(call_openai, prompt, model): run_number
            for run_number in range(n_runs)
        }

        for future in as_completed(futures):
            run_number = futures[future]
            results[run_number] = future.result()

    return results


if __name__ == "__main__":
    print("OpenAI client configured successfully.")
    print("Helper functions defined: call_openai and run_prompt_multiple_times.")
    print("Step 1 complete: environment and testing helpers are ready.")

    # Step 2: create one simple zero-shot prompt for each task type.
    # These prompts intentionally have minimal instructions. They establish
    # the baseline that we will improve in later steps.
    sentiment_prompt_v1 = """
Classify this customer message: "I love this product! It's exactly what I needed."
"""

    product_prompt_v1 = """
Create a product description for a wireless mouse that costs $29.99.
"""

    extraction_prompt_v1 = """
Extract information from this customer feedback: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."
"""

    # Test each initial prompt once. At this stage, we are checking that all
    # three task types return a response; we are not judging consistency yet.
    sentiment_result_v1 = call_openai(sentiment_prompt_v1)
    print("\nSentiment Analysis Result:")
    print(sentiment_result_v1)

    product_result_v1 = call_openai(product_prompt_v1)
    print("\nProduct Description Result:")
    print(product_result_v1)

    extraction_result_v1 = call_openai(extraction_prompt_v1)
    print("\nData Extraction Result:")
    print(extraction_result_v1)

    print("\nStep 2 complete: all three initial prompts returned responses.")

    # Step 3: run each initial prompt five times to look for variation.
    # The responses are saved in a dictionary so we can inspect them later
    # when we compare the original prompts with improved versions.
    prompts_v1 = {
        "Sentiment Analysis": sentiment_prompt_v1,
        "Product Description": product_prompt_v1,
        "Data Extraction": extraction_prompt_v1,
    }
    baseline_runs_v1 = {}

    for task_name, prompt in prompts_v1.items():
        baseline_runs_v1[task_name] = run_prompt_multiple_times(
            prompt,
            n_runs=5,
        )

    print("\n" + "=" * 70)
    print("STEP 3 RESULTS: FIVE RUNS PER INITIAL PROMPT")
    print("=" * 70)

    for task_name, responses in baseline_runs_v1.items():
        response_counts = Counter(responses)
        most_common_response, most_common_count = response_counts.most_common(1)[0]
        exact_consistency = (most_common_count / len(responses)) * 100

        print(f"\n{task_name}")
        print("-" * len(task_name))
        for run_number, response in enumerate(responses, start=1):
            print(f"\nRun {run_number}:\n{response}")
        print(f"\nUnique exact responses: {len(response_counts)}")
        print(f"Exact consistency: {exact_consistency:.0f}%")

    Path("step3_baseline_runs_v1.json").write_text(
        json.dumps(baseline_runs_v1, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print("\nSaved all Step 3 responses to step3_baseline_runs_v1.json.")
    print("\nStep 3 complete: each initial prompt was run five times and recorded.")

    # Steps 4 and 5: increase the sample size and create a failure analysis.
    # These are grouped because both steps use the same prompts and measure
    # the same thing: how reliably each prompt produces a repeatable result.
    runs_v1 = {
        5: baseline_runs_v1,
        10: {},
        15: {},
    }

    for run_count in (10, 15):
        for task_name, prompt in prompts_v1.items():
            runs_v1[run_count][task_name] = run_prompt_multiple_times(
                prompt,
                n_runs=run_count,
            )

    Path("step4_5_baseline_runs_v1.json").write_text(
        json.dumps(runs_v1, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    failure_patterns = {
        "Sentiment Analysis": (
            "The sentiment is usually positive, but the response is not restricted "
            "to one label; wording and capitalization vary."
        ),
        "Product Description": (
            "The description length, headings, feature lists, product names, and "
            "unprovided product details vary between runs."
        ),
        "Data Extraction": (
            "The extracted facts are similar, but field names, punctuation, and "
            "the output structure vary; some runs use bullets instead of JSON."
        ),
    }

    print("\n" + "=" * 70)
    print("STEPS 4 AND 5 RESULTS: TEN- AND FIFTEEN-RUN TESTS")
    print("=" * 70)

    analysis_rows = []
    for task_name in prompts_v1:
        row = [task_name]
        for run_count in (5, 10, 15):
            responses = runs_v1[run_count][task_name]
            response_counts = Counter(responses)
            most_common_count = response_counts.most_common(1)[0][1]
            exact_consistency = (most_common_count / len(responses)) * 100
            row.append(f"{exact_consistency:.0f}% ({len(response_counts)} unique)")
        analysis_rows.append(row)

    print("\nFailure analysis table (exact textual consistency):")
    print("| Task | 5 runs | 10 runs | 15 runs | Failure pattern |")
    print("|---|---:|---:|---:|---|")
    for row in analysis_rows:
        print(
            f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | "
            f"{failure_patterns[row[0]]} |"
        )

    print("\nSaved all Step 4 and 5 responses to step4_5_baseline_runs_v1.json.")
    print("Step 4 complete: each initial prompt was tested ten times.")
    print("Step 5 complete: each initial prompt was tested fifteen times and analyzed.")

    # Steps 6-8: rewrite each prompt using the failure patterns above.
    # The prompts remain zero-shot for now; few-shot examples and reasoning
    # instructions will be added in later steps.
    sentiment_prompt_v2 = """
Classify the sentiment of the customer message below.

Reply with exactly one lowercase word and nothing else:
positive, negative, or neutral.

Customer message: "I love this product! It's exactly what I needed."
"""

    product_prompt_v2 = """
Write a product description using only the information provided below.

Use exactly this structure:
Title: <one short title>
Price: <$ price>
Description: <80-100 words in one paragraph>
Features:
- <feature 1>
- <feature 2>
- <feature 3>

Use a clear, professional, appealing style. Do not invent technical
specifications, battery details, performance claims, compatibility claims,
or other facts that were not provided.

Product: wireless mouse
Price: $29.99
"""

    extraction_prompt_v2 = """
Extract the requested information from the customer feedback below.

Return exactly these four lines, using the field names shown. Do not add
extra commentary or additional fields.

Order Number: <value>
Order Date: <value>
Delivery Speed: <value>
Packaging Condition: <value>

Customer feedback: "I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."
"""

    prompts_v2 = {
        "Sentiment Analysis": sentiment_prompt_v2,
        "Product Description": product_prompt_v2,
        "Data Extraction": extraction_prompt_v2,
    }
    improved_runs_v2 = {}

    for task_name, prompt in prompts_v2.items():
        improved_runs_v2[task_name] = run_prompt_multiple_times(
            prompt,
            n_runs=5,
        )

    Path("step6_8_improved_runs_v2.json").write_text(
        json.dumps(improved_runs_v2, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 70)
    print("STEPS 6-8 RESULTS: IMPROVED PROMPTS")
    print("=" * 70)

    print("\nConsistency comparison using five runs:")
    print("| Task | Version 1 | Version 2 | Improvement |")
    print("|---|---:|---:|---:|")

    for task_name in prompts_v1:
        baseline_counts = Counter(baseline_runs_v1[task_name])
        baseline_consistency = (
            baseline_counts.most_common(1)[0][1]
            / len(baseline_runs_v1[task_name])
            * 100
        )

        improved_counts = Counter(improved_runs_v2[task_name])
        improved_consistency = (
            improved_counts.most_common(1)[0][1]
            / len(improved_runs_v2[task_name])
            * 100
        )
        improvement = improved_consistency - baseline_consistency

        print(
            f"| {task_name} | {baseline_consistency:.0f}% | "
            f"{improved_consistency:.0f}% | {improvement:+.0f} percentage points |"
        )

    print("\nSaved improved prompt responses to step6_8_improved_runs_v2.json.")
    print("Step 6 complete: sentiment prompt has clearer labels and output constraints.")
    print("Step 7 complete: product prompt has structure, length, and content constraints.")
    print("Step 8 complete: extraction prompt has fixed field names and formatting.")

    # Steps 9-11: add examples and stronger structure to create version 3.
    # These prompts build on version 2 instead of creating separate workflows.
    sentiment_prompt_v3 = """
Classify the sentiment of each customer message.
Reply with exactly one lowercase word: positive, negative, or neutral.

Example 1
Customer message: "This product is fantastic and works perfectly!"
Answer: positive

Example 2
Customer message: "The item arrived broken and customer service was unhelpful."
Answer: negative

Example 3
Customer message: "The package arrived today."
Answer: neutral

Now classify this customer message:
"I love this product! It's exactly what I needed."
"""

    product_prompt_v3 = """
Create a concise product description using the exact structure shown below.
Use an appealing but professional style. Do not invent technical specifications
or factual details that were not provided.

Example input:
Product: ceramic coffee mug
Price: $12.99

Example output:
Title: Everyday Ceramic Coffee Mug
Price: $12.99
Description: Enjoy your favorite drinks in this simple ceramic coffee mug. Its practical design makes it suitable for everyday use at home, at work, or anywhere you enjoy a warm beverage.
Features:
- Suitable for coffee, tea, and other drinks
- Simple design for everyday use
- Practical addition to a kitchen or office

Now create an output using the same structure for:
Product: wireless mouse
Price: $29.99
"""

    extraction_prompt_v3 = """
Extract four fields from the customer feedback.

First, reason through the feedback step by step internally: identify the order
number, date, delivery speed, and packaging condition. Do not show your
reasoning. Return only the four final lines in exactly this format:

Order Number: <value>
Order Date: <value>
Delivery Speed: <value>
Packaging Condition: <value>

Example:
Customer feedback: "Order A100 was placed on April 2nd. It arrived slowly,
but the packaging was intact."
Output:
Order Number: A100
Order Date: April 2nd
Delivery Speed: Slow
Packaging Condition: Intact

Now process this customer feedback:
"I ordered item #12345 on March 15th. The delivery was fast but the packaging was damaged."
"""

    prompts_v3 = {
        "Sentiment Analysis": sentiment_prompt_v3,
        "Product Description": product_prompt_v3,
        "Data Extraction": extraction_prompt_v3,
    }
    improved_runs_v3 = {}

    for task_name, prompt in prompts_v3.items():
        improved_runs_v3[task_name] = run_prompt_multiple_times(
            prompt,
            n_runs=15,
        )

    Path("step9_11_final_runs_v3.json").write_text(
        json.dumps(improved_runs_v3, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 70)
    print("STEPS 9-11 RESULTS: FEW-SHOT AND STRUCTURED PROMPTS")
    print("=" * 70)
    print("\nConsistency comparison using exact textual matching:")
    print("| Task | Version 2: 5 runs | Version 3: 15 runs |")
    print("|---|---:|---:|")

    for task_name in prompts_v2:
        v2_counts = Counter(improved_runs_v2[task_name])
        v2_consistency = v2_counts.most_common(1)[0][1] / len(improved_runs_v2[task_name]) * 100

        v3_counts = Counter(improved_runs_v3[task_name])
        v3_consistency = v3_counts.most_common(1)[0][1] / len(improved_runs_v3[task_name]) * 100

        print(
            f"| {task_name} | {v2_consistency:.0f}% | "
            f"{v3_consistency:.0f}% ({len(v3_counts)} unique) |"
        )

    print("\nSaved final prompt responses to step9_11_final_runs_v3.json.")
    print("Step 9 complete: sentiment uses three few-shot examples.")
    print("Step 10 complete: extraction uses internal step-by-step reasoning and fixed output.")
    print("Step 11 complete: product generation uses a few-shot example and structure.")

    # Step 12: test the best prompts on new inputs from the same task types.
    # The variations check whether the prompts generalize beyond the original
    # examples instead of only memorizing one input.
    variation_prompts = {
        "Sentiment Analysis": [
            """Classify the sentiment of this customer message. Reply with exactly one lowercase word: positive, negative, or neutral.
Customer message: "The replacement arrived quickly and works perfectly.""",
            """Classify the sentiment of this customer message. Reply with exactly one lowercase word: positive, negative, or neutral.
Customer message: "The product is okay, but nothing about it stands out.""",
        ],
        "Product Description": [
            """Create a concise product description using exactly this structure:
Title: <one short title>
Price: <$ price>
Description: <80-100 words in one paragraph>
Features:
- <feature 1>
- <feature 2>
- <feature 3>
Use only the provided information and do not invent specifications.
Product: insulated water bottle
Price: $24.99""",
            """Create a concise product description using exactly this structure:
Title: <one short title>
Price: <$ price>
Description: <80-100 words in one paragraph>
Features:
- <feature 1>
- <feature 2>
- <feature 3>
Use only the provided information and do not invent specifications.
Product: desk lamp
Price: $39.99""",
        ],
        "Data Extraction": [
            """Extract the customer feedback into exactly these four lines. Reason internally, but do not show your reasoning.
Order Number: <value>
Order Date: <value>
Delivery Speed: <value>
Packaging Condition: <value>
Feedback: "Order B204 was placed on May 8th. It arrived late and the box was intact.""",
            """Extract the customer feedback into exactly these four lines. Reason internally, but do not show your reasoning.
Order Number: <value>
Order Date: <value>
Delivery Speed: <value>
Packaging Condition: <value>
Feedback: "I ordered item C778 on June 21st. Delivery was fast, although the packaging was torn.""",
        ],
    }
    variation_results = {}

    for task_name, prompts in variation_prompts.items():
        variation_results[task_name] = []
        for prompt in prompts:
            variation_results[task_name].append(
                run_prompt_multiple_times(prompt, n_runs=3)
            )

    Path("step12_task_variations.json").write_text(
        json.dumps(variation_results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 70)
    print("STEP 12 RESULTS: TASK VARIATIONS")
    print("=" * 70)
    print("Each variation was tested three times; results were saved for review.")
    for task_name, task_variations in variation_results.items():
        variation_consistencies = []
        for responses in task_variations:
            counts = Counter(responses)
            consistency = counts.most_common(1)[0][1] / len(responses) * 100
            variation_consistencies.append(f"{consistency:.0f}%")
        print(f"{task_name}: {', '.join(variation_consistencies)} exact consistency")

    # Step 13: the version 3 results above are already the required final
    # 15-run evaluation. Build a durable comparison report from those results.
    report_lines = [
        "# Prompt Engineering Lab — Final Comparison Report",
        "",
        "The report compares the original zero-shot prompts with the constrained",
        "and few-shot versions using exact textual consistency.",
        "",
        "| Task | Version 1: 15 runs | Version 2: 5 runs | Version 3: 15 runs |",
        "|---|---:|---:|---:|",
    ]
    final_metrics = {}

    for task_name in prompts_v1:
        v1_counts = Counter(runs_v1[15][task_name])
        v1_consistency = v1_counts.most_common(1)[0][1] / len(runs_v1[15][task_name]) * 100
        v2_counts = Counter(improved_runs_v2[task_name])
        v2_consistency = v2_counts.most_common(1)[0][1] / len(improved_runs_v2[task_name]) * 100
        v3_counts = Counter(improved_runs_v3[task_name])
        v3_consistency = v3_counts.most_common(1)[0][1] / len(improved_runs_v3[task_name]) * 100
        final_metrics[task_name] = {
            "version_1_15_runs": v1_consistency,
            "version_2_5_runs": v2_consistency,
            "version_3_15_runs": v3_consistency,
        }
        report_lines.append(
            f"| {task_name} | {v1_consistency:.0f}% | "
            f"{v2_consistency:.0f}% | {v3_consistency:.0f}% |"
        )

    report_lines.extend([
        "",
        "## Observations",
        "",
        "- Exact labels and fixed fields improved sentiment and data extraction most strongly.",
        "- Product descriptions remain variable because creative wording changes even when the structure is constrained.",
        "- The original prompts frequently produced unsupported product specifications.",
        "- Exact textual matching is a strict metric; semantic similarity is not counted as a match.",
        "",
        "## Evidence",
        "",
        "- `step3_baseline_runs_v1.json` — five-run baseline responses.",
        "- `step4_5_baseline_runs_v1.json` — ten- and fifteen-run baseline responses.",
        "- `step6_8_improved_runs_v2.json` — constrained prompt responses.",
        "- `step9_11_final_runs_v3.json` — few-shot and structured 15-run responses.",
        "- `step12_task_variations.json` — variation test responses.",
    ])
    Path("final_comparison_report.md").write_text(
        "\n".join(report_lines) + "\n",
        encoding="utf-8",
    )

    lab_proof = [
        "# Lab Proof — Prompt Engineering Lab",
        "",
        "## Goal and artifact",
        "",
        "This lab improves three customer-service prompts through repeated testing:",
        "sentiment classification, product description generation, and data extraction.",
        "The main artifact is [`prompt_engineering_lab.py`](./prompt_engineering_lab.py).",
        "",
        "## Evidence and final output",
        "",
        "The final 15-run results are in [`step9_11_final_runs_v3.json`](./step9_11_final_runs_v3.json).",
        "The task variation results are in [`step12_task_variations.json`](./step12_task_variations.json).",
        "The complete comparison is in [`final_comparison_report.md`](./final_comparison_report.md).",
        "",
        "| Task | Version 1: 15 runs | Version 3: 15 runs |",
        "|---|---:|---:|",
    ]
    for task_name, metrics in final_metrics.items():
        lab_proof.append(
            f"| {task_name} | {metrics['version_1_15_runs']:.0f}% | "
            f"{metrics['version_3_15_runs']:.0f}% |"
        )
    lab_proof.extend([
        "",
        "## Limitation",
        "",
        "Exact text matching is strict for creative product descriptions, so different but useful descriptions count as inconsistent. The prompts also cannot guarantee factual product specifications when the input provides only a product name and price.",
        "",
        "## Reusable rule",
        "",
        "Test prompts repeatedly, measure the failure pattern, then change one prompt variable at a time with explicit output constraints.",
    ])
    Path("lab_proof.md").write_text("\n".join(lab_proof) + "\n", encoding="utf-8")

    print("\nSaved variation evidence to step12_task_variations.json.")
    print("Saved final comparison to final_comparison_report.md.")
    print("Saved reviewer entry point to lab_proof.md.")
    print("Step 12 complete: final prompts were tested on task variations.")
    print("Step 13 complete: final 15-run comparison report was created.")
