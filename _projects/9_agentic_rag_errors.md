---
layout: page
title: "The Three RAG Pipeline Errors"
description: "Context error, context assembly error and answer completeness: which step lost the fact, and why the fix is different each time."
importance: 9
category: agentic programming
---

When a RAG answer is wrong, "the model hallucinated" is rarely the useful explanation. Follow one fact through the pipeline and see where it disappears.

| Error                      | What happened                                                 | Fix                                   |
| -------------------------- | ------------------------------------------------------------- | ------------------------------------- |
| **Context error**          | The search never found the passage                            | Search, chunking, coverage            |
| **Context assembly error** | The passage was found, but part of it never reached the model | What is put next to it in the prompt  |
| **Answer completeness**    | The model had every fact and left one out                     | The prompt, or a check and one repair |

No prompt can fix the first two, because the model never saw the fact.

## The same search, three ways to build the context

59 questions about tables in GEHA coverage policies. The search results are identical in all three rows. Only what is sent to the model differs.

| What the model gets           | Context complete | Answer complete | Tokens |
| ----------------------------- | ---------------: | --------------: | -----: |
| The matching table rows       |              41% |             41% |    299 |
| The whole table               |              69% |             69% |    476 |
| The whole table and its notes |         **100%** |         **93%** |    896 |

Most of the gain came from assembly, with no change to the search or the model. After that, the missing 7% were facts the model had and didn't mention.

The 100% is partly built in: the questions about exceptions were written from those same notes. Exceptions on other pages aren't covered.

## Two examples from a data room

**Context error.** A union petition was in a footnote. The search packed five topics into one query, so the footnote came 8th, and only the first 6 results were kept. Searching for the one word `NLRB` puts it first.

**Context assembly error.** The right paragraph was found and then cut at 150 tokens, in the middle of a sentence. The loan total came after the cut. Returning paragraphs whole raised the checks with every fact in one place from 21 to 23 of 36, for about 18% more search text.

## How to tell them apart

For each question, list the facts a full answer needs. Then code can look for each fact twice, in the context and in the answer:

| In the context? | In the answer? | Result                    |
| --------------- | -------------- | ------------------------- |
| Yes             | Yes            | Correct                   |
| Yes             | No             | Answer not complete       |
| No              | No             | Context or assembly error |
| No              | Yes            | Unsupported claim         |

[The benchmark](https://github.com/dougc333/geha/tree/main/context_assembly_benchmarks)

{% assign more = site.posts | where: "topic", "rag_errors" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
