
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from openai import (
    OpenAI,
    AuthenticationError,
    APIConnectionError,
    APIStatusError
)

# 1. CONFIGURATION

env_path = Path(
    r"C:\Users\prins\OneDrive\Desktop\ironhack\Day 4\API.env"
)

load_dotenv(dotenv_path=env_path)

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("ERROR: API key not found.")
    raise SystemExit(1)

client = OpenAI(api_key=api_key, timeout=60.0)

MODEL = "gpt-5.6-luna"


# 2. COMMON API FUNCTION

def call_openai(prompt):

    response = client.responses.create(
        model=MODEL,
        reasoning={"effort": "medium"},
        input=prompt
    )

    output = response.output_text.strip()

    usage = getattr(response, "usage", None)

    tokens = {
        "input_tokens": getattr(usage, "input_tokens", 0) or 0,
        "output_tokens": getattr(usage, "output_tokens", 0) or 0,
        "total_tokens": getattr(usage, "total_tokens", 0) or 0
    }

    return output, tokens


# 3. VARIATION 1: SENTIMENT ANALYSIS
# New negative customer feedback

sentiment_input = (
    "I am extremely disappointed with these headphones. "
    "The sound keeps cutting out, the battery lasts less "
    "than an hour, and customer support has ignored my "
    "three emails."
)

sentiment_prompt = f"""
You are a sentiment analysis assistant for TechFlow Solutions.

Classify customer feedback into exactly one category:
positive, negative or neutral.

EXAMPLES:

Customer feedback:
"Excellent product. Everything works perfectly."
Classification: positive

Customer feedback:
"Very disappointed. The product stopped working after
two days."
Classification: negative

Customer feedback:
"The product arrived yesterday. It is black and has
three buttons."
Classification: neutral

CLASSIFICATION RULES:

- Positive: The overall experience is favourable.
- Negative: The overall experience expresses dissatisfaction,
  frustration or serious problems.
- Neutral: The message is mainly factual without clear
  positive or negative sentiment.
- Mixed feedback: Consider the overall experience and give
  greater weight to serious unresolved problems.

NEW CUSTOMER FEEDBACK:

"{sentiment_input}"

Return exactly one lowercase label:
positive, negative or neutral.

Do not provide explanations or additional text.
"""


# 4. VARIATION 2: PRODUCT DESCRIPTION
# Different product and target audience

product_input = """
Product: Insulated Lunch Bag
Material: Recycled polyester
Capacity: 8 litres
Features: Insulated lining, adjustable shoulder strap,
front pocket
Target audience: Office workers
"""

product_prompt = f"""
You are an e-commerce product copywriter.

Create a professional product description using the
information provided.

FOLLOW THESE EXAMPLES OF STRUCTURE AND STYLE:

Example 1:

Product: Insulated Travel Bottle
Material: Stainless steel
Capacity: 500 ml
Features: Screw-top lid, double-wall construction
Target audience: Commuters

Title: Insulated Travel Bottle

A practical travel bottle designed for everyday use.
Its stainless steel construction and 500 ml capacity
provide a straightforward option for carrying drinks.
The screw-top lid and double-wall construction are
useful features for people on the move.

- Stainless steel construction
- 500 ml capacity
- Screw-top lid and double-wall construction


Example 2:

Product: Recycled Felt Laptop Sleeve
Material: Recycled felt
Size: 15 inches
Features: Zipper closure, slim design
Target audience: Professionals

Title: Recycled Felt Laptop Sleeve

Designed for professionals, this laptop sleeve offers
a simple way to carry a 15-inch laptop. Made from
recycled felt, it combines a slim design with a zipper
closure for everyday use.

- Recycled felt material
- Suitable for a 15-inch laptop
- Slim design and zipper closure


NOW CREATE A DESCRIPTION FOR THIS PRODUCT:

{product_input}

STRICT REQUIREMENTS:

1. Write 80-100 words in total, including the title
   and bullet points.
2. Include one descriptive title.
3. Write exactly one paragraph.
4. Include exactly three bullet points.
5. Use a professional e-commerce marketing tone.
6. Explain practical value for the target audience.
7. Use only product facts explicitly provided.
8. Do not invent specifications, accessories,
   performance claims or benefits.
9. Do not introduce unsupported use cases.
10. Check the word count and structure internally.

Return only the finished product description.
"""


# 5. VARIATION 3: DATA EXTRACTION
# Some information is deliberately missing

extraction_input = (
    "The TechFlow X200 headphones have excellent sound "
    "quality, but the volume buttons stopped working "
    "after a few days. I am disappointed because I use "
    "them every day."
)

expected_keys = [
    "product",
    "purchase_time",
    "positive_feedback",
    "issue",
    "support_contacted",
    "support_response",
    "requested_resolution"
]

extraction_prompt = f"""
You are a data extraction assistant for TechFlow Solutions.

Extract information from the customer feedback below.

CUSTOMER FEEDBACK:

"{extraction_input}"

RETURN EXACTLY THIS JSON STRUCTURE:

{{
    "product": "",
    "purchase_time": "",
    "positive_feedback": "",
    "issue": "",
    "support_contacted": "",
    "support_response": "",
    "requested_resolution": ""
}}

FIELD DEFINITIONS:

- product: Product name.
- purchase_time: When it was purchased.
- positive_feedback: Positive comments.
- issue: Product problem or defect.
- support_contacted: Whether support was contacted.
- support_response: Whether support responded.
- requested_resolution: What the customer wants.

INTERNAL REASONING AND VERIFICATION:

Before answering, internally:

1. Review the complete feedback.
2. Identify facts explicitly stated.
3. Match facts to the correct fields.
4. Check which fields have no supporting information.
5. Use an empty string for missing information.
6. Do not infer purchase dates, support contact
   or requested resolutions.
7. Verify the JSON structure and string values.

Do not reveal internal reasoning.

Return valid JSON only, with exactly the seven specified
keys in the specified order. Every value must be a string.

Do not add explanations or other text.
"""


# 6. DEFINE THE THREE TESTS

tests = [
    {
        "task": "Sentiment Analysis V3",
        "input": sentiment_input,
        "prompt": sentiment_prompt,
        "expected": "negative"
    },
    {
        "task": "Product Description V3",
        "input": product_input,
        "prompt": product_prompt,
        "expected": "80-100 words, title, paragraph and 3 bullets"
    },
    {
        "task": "Data Extraction V3",
        "input": extraction_input,
        "prompt": extraction_prompt,
        "expected": "7 JSON keys, string values, empty strings for missing facts"
    }
]


# 7. EXECUTE ONE API CALL PER TASK

results = {
    "experiment": "Step 12 - Task Variations",
    "model": MODEL,
    "tests": []
}

total_input_tokens = 0
total_output_tokens = 0
total_tokens = 0

print("\n" + "=" * 60)
print("STEP 12 - TASK VARIATION TESTS")
print("=" * 60)

try:

    for test in tests:

        print(f"\nTESTING: {test['task']}")
        print("-" * 60)

        output, usage = call_openai(test["prompt"])

        total_input_tokens += usage["input_tokens"]
        total_output_tokens += usage["output_tokens"]
        total_tokens += usage["total_tokens"]

        result = {
            "task": test["task"],
            "input": test["input"],
            "expected": test["expected"],
            "output": output,
            "token_usage": usage
        }

        # Sentiment validation

        if test["task"] == "Sentiment Analysis V3":

            result["format_pass"] = (
                output in ["positive", "negative", "neutral"]
            )

            result["classification_pass"] = (
                output == test["expected"]
            )

        # Product description validation

        elif test["task"] == "Product Description V3":

            words = output.split()

            bullet_lines = [
                line for line in output.splitlines()
                if line.strip().startswith("- ")
            ]

            result["word_count"] = len(words)
            result["word_count_pass"] = 80 <= len(words) <= 100
            result["bullet_count"] = len(bullet_lines)
            result["bullet_count_pass"] = len(bullet_lines) == 3
            result["title_present"] = len(output.splitlines()) > 0

        # Data extraction validation

        elif test["task"] == "Data Extraction V3":

            try:

                extracted = json.loads(output)

                result["json_valid"] = isinstance(extracted, dict)

                result["keys_valid"] = (
                    result["json_valid"]
                    and list(extracted.keys()) == expected_keys
                )

                result["values_valid"] = (
                    result["keys_valid"]
                    and all(
                        isinstance(value, str)
                        for value in extracted.values()
                    )
                )

                result["missing_information_handled"] = (
                    result["values_valid"]
                    and extracted["purchase_time"] == ""
                    and extracted["support_contacted"] == ""
                    and extracted["support_response"] == ""
                    and extracted["requested_resolution"] == ""
                )

            except (json.JSONDecodeError, TypeError):

                result["json_valid"] = False
                result["keys_valid"] = False
                result["values_valid"] = False
                result["missing_information_handled"] = False

        results["tests"].append(result)

        print("\nInput:")
        print(test["input"])

        print("\nOutput:")
        print(output)

        print("\nExpected:")
        print(test["expected"])

        print(f"\nToken usage: {usage['total_tokens']}")

    # 8. SAVE EVIDENCE

    results["total_token_usage"] = {
        "input_tokens": total_input_tokens,
        "output_tokens": total_output_tokens,
        "total_tokens": total_tokens
    }

    output_file = Path("task_variations_results.json")

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("STEP 12 TESTING COMPLETE")
    print("=" * 60)

    print("API calls completed:", len(results["tests"]))
    print("Input tokens:", total_input_tokens)
    print("Output tokens:", total_output_tokens)
    print("Total tokens:", total_tokens)
    print(f"Evidence saved to: {output_file.resolve()}")

    print("=" * 60)

except (
    AuthenticationError,
    APIConnectionError,
    APIStatusError
) as error:

    print(f"\nAPI ERROR: {error}")
    print("Testing stopped. Check the output before retrying.")
