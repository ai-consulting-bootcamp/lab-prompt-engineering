
# Prompt Engineering — Final Evaluation Report

**Author:** Ha Son Phuong  
**Date:** December 7, 2026  
**Course:** Ironhack AI Consulting & Integration Bootcamp

## 1. Objective

The objective of this lab was to investigate how different
prompt engineering techniques influence the consistency,
accuracy and reliability of AI-generated responses.

I chose luxury watch e-commerce as my business scenario
because it combines customer service, product communication
and structured data processing.

I focused on three tasks:

- Customer sentiment analysis
- Editorial product description generation
- Structured customer feedback extraction

## 2. Experimental Methodology

I used GPT-4o-mini with a temperature of 0.7 and kept
the model settings unchanged throughout the experiments.

I developed three prompt versions:

- V1: Basic zero-shot prompts.
- V2: Clear instructions, business rules, output formats
  and constraints.
- V3: Few-shot examples, structured reasoning and
  additional editorial guidelines.

I conducted initial experiments with 5, 10 and 15 runs,
followed by prompt iterations, task variations and a
final 15-run experiment for each V3 prompt.

The systematic experiments produced 295 responses.

All responses were recorded, including unsuccessful
results, to avoid selectively presenting positive outcomes.

## 3. Final Performance Comparison

| Metric | V1 | V2 | V3 | V3 Final |
|---|---:|---:|---:|---:|
| Sentiment consistency | 6.67% | 100% | 100% | 100% |
| Strict sentiment accuracy | 0% | 100% | 100% | 100% |
| Sentiment format adherence | 0% | 100% | 100% | 100% |
| Product structure adherence | 0% | 100% | 100% | 93.33% |
| Product extended pass rate | 0% | 60% | 46.67% | 40% |
| No detected generic phrases | 6.67% | 13.33% | 66.67% | 60% |
| Extraction consistency | 6.67% | 73.33% | 86.67% | 86.67% |
| JSON validity | 0% | 100% | 100% | 100% |
| Extraction field accuracy | 0% | 77.50% | 87.50% | 87.50% |
| Complete extraction pass | 0% | 0% | 0% | 0% |

V1 was evaluated against the final business requirements.
A zero score does not necessarily mean that the model
failed to understand the input. It can also indicate
that the response was unsuitable for automated processing.

## 4. Sentiment Analysis

The most significant improvement occurred between
V1 and V2.

Introducing clear classification rules and requiring
a single-word response increased exact-match consistency
from 6.67% to 100%.

My classification rule prioritizes actionable customer
complaints, even when the customer also expresses
satisfaction with the product.

Adding few-shot examples in V3 did not produce further
measurable improvements.

Both versions also successfully classified subtle positive
feedback and sarcastic negative feedback during the
generalization tests.

I would prefer V2 for further business testing because
it achieves the same measured results with a shorter
and simpler prompt.

## 5. Product Description Generation

My objective was to create refined editorial descriptions
that communicate the individual character of a luxury
watch without exaggerated marketing language.

I believe that a luxury product should communicate its
value through design, craftsmanship, character and
heritage rather than purchase pressure.

The introduction of verified product information in V2
improved factual grounding and standardized the output.

My personal editorial examples in V3 helped reduce
some generic luxury expressions.

The percentage of responses without detected generic
phrases increased from 13.33% in V2 to 60% in the
final V3 experiment.

However, the extended pass rate decreased from
60% to 40%.

I also observed that the descriptions continued to
follow similar narrative patterns despite the
additional editorial guidance.

Testing the Vacheron Constantin Historiques 222 and
Girard-Perregaux Laureato demonstrated that the
stylistic improvements did not generalize equally
well to every product.

I would use the generated content as a draft rather
than publish it automatically.

## 6. Data Extraction

Introducing an explicit JSON structure and separating
extracted facts from AI interpretations significantly
improved the usability of the responses.

Both V2 and V3 achieved 100% JSON validity and
structure adherence on the original test input.

Structured reasoning improved field-level accuracy
from 77.50% to 87.50%.

However, the complete record pass rate remained 0%.

The model consistently failed to preserve the
approximate nature of the customer's purchase price.

Although the delivery duration was correctly extracted
as approximate, the price was usually converted into
an exact-looking numerical value.

The more complex generalization tests revealed further
limitations, including:

- Incorrect classification of case diameter as a
  product reference.
- Loss of information from approximate price ranges.
- Incomplete representation of conditional requests.
- Omission of additional customer complaints.

These problems demonstrate that valid JSON does not
guarantee accurate or complete business information.

I would consider redesigning the data structure to
support numerical uncertainty, multiple complaint
categories and conditional customer expectations.

Deterministic validation and human review would also
be necessary before integrating the solution into a CRM.

## 7. Business Recommendations

| Task | Recommended approach |
|---|---|
| Sentiment analysis | V2 with clear business rules and further validation |
| Product descriptions | V3 for editorial drafts, combined with automated validation and human review |
| Data extraction | Further prompt development, schema redesign and deterministic validation |

I would not automatically recommend the most advanced
prompting technique for every business application.

The appropriate approach depends on the complexity
of the task, implementation costs, reliability
requirements and consequences of incorrect outputs.

## 8. Limitations

The experiments used a limited number of distinct
inputs and repetitions.

Repeatedly testing the same input measures response
consistency rather than broad real-world accuracy.

The sentiment tests did not independently evaluate
a clearly neutral customer message.

Some prompt iterations introduced multiple changes,
making it difficult to isolate the contribution of
each individual prompting technique.

The editorial evaluation relied partly on a limited
keyword list and could not fully measure writing quality.

The extraction evaluation used strict field matching.
This was useful for testing integration requirements,
but it did not capture every semantic detail.

I also discovered an error in my product evaluation
code, where trailing whitespace caused valid Markdown
headings to be incorrectly classified as failures.

I corrected the evaluation and applied the same
criteria to both prompt versions.

Actual token usage and API costs were not measured.

## 9. Personal Learning Reflection

My most important takeaway is that prompt engineering
is not simply about writing increasingly detailed
instructions.

It requires understanding the business problem,
defining measurable requirements, testing systematically
and critically reviewing both the AI responses and
the evaluation methodology.

I was particularly interested in discovering that
more advanced prompts sometimes performed worse
than simpler ones.

From an AI consulting perspective, this means that
I should not recommend a technique merely because
it is more sophisticated.

Instead, I should evaluate whether it delivers a
measurable improvement and whether that improvement
justifies the additional complexity.

In a real implementation, I would combine prompt
engineering with reliable data structures,
automated validation, monitoring and human oversight.

## 10. Supporting Evidence

- [Implementation notebook](prompt_engineering_lab.ipynb)
- [Master experiment dataset](output/master_experiment_results.csv)
- [Final comparison table](output/final_comparison_table.csv)
- [Final comparison metrics](output/final_comparison_metrics.csv)
- [Final V3 raw responses](output/v3_final_results.json)
- [Generalization test results](output/all_task_variations.csv)
- [Extraction field-level evaluation](output/final_extraction_field_accuracy.csv)

### Performance Visualizations

![Sentiment analysis](output/final_sentiment_analysis_comparison.png)

![Product description](output/final_product_description_comparison.png)

![Data extraction](output/final_data_extraction_comparison.png)
