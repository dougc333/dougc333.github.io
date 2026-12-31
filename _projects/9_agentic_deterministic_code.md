---
layout: page
title: "Replacing LLM Calls with Deterministic Code"
description: "A pipeline is run again and again. An LLM call may answer differently each time, so it can not be used to backfill."
importance: 14
category: agentic programming
---

A backfill runs the pipeline again over old data, because a field was added or a bug was fixed. The rule is that everything you didn't change comes out the same. An LLM call breaks that rule.

- **The model changes.** Weights are updated and versions are retired. The model that read last year's files may be gone.
- **The answer varies.** Even at temperature 0, the same prompt can give slightly different output.
- **It costs the full price again,** every time.

So a difference after a backfill could be your fix or a new answer from the model, and you can't tell which.

## Use the model once, then keep the code

1. Let the model read the hard page.
2. Check the result against the page.
3. Save it as a **spec file** with a fingerprint of the source file.
4. From then on, code builds the output from the spec. If the file changes, the fingerprint no longer matches, and the page goes back to step 1.

The model writes the recipe. Code cooks it every time after that.

## Measured

| Corpus                                     | Read by code       | Still needs a model |
| ------------------------------------------ | ------------------ | ------------------- |
| 35 coverage policies, 258 pages            | 251 pages          | 7 pages, once       |
| 3 annual reports, 210 tables               | 196 tables         | 14 tables           |
| Provider directories, 359,490 unique pages | 99.8% of the pages | None used           |

- **Same output:** 12 table regions were extracted twice in separate folders. The HTML, images and text were identical, byte for byte.
- **Speed:** one table took about 1 second with code. The model took 140 seconds, and a person still had to review it.

## Saved replies are not a backfill

You can store every model reply and play it back. That makes a run repeatable: a failed agent run was replayed with byte-identical inputs nine days later. But a saved reply only answers the exact same input. Change one character of the prompt, or add one document, and you are calling the model again.

Do keep them, for finding out what went wrong. [An example]({% link _projects/5_agent_hallucinations.md %}).

## Where a model still belongs

- The first read of a layout that nobody has seen.
- Pages without usable text, such as scans.
- Turning a person's question into a lookup.

Code is also wrong sometimes, and it is wrong the same way every time. That makes it easy to find, and one fix repairs every page. It also means a mistake can sit in 100,000 rows, so [check the checks]({% link _projects/9_agentic_500k_pages.md %}).

[The coverage policy kit](https://github.com/dougc333/geha/tree/main/coverage_policy_kit) · [Table specs](https://github.com/dougc333/geha/tree/main/temporal_crawler)

{% assign more = site.posts | where: "topic", "deterministic_code" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
