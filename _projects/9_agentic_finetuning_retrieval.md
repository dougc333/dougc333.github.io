---
layout: page
title: "Fine-Tuning Embeddings and Rerankers: Is It Worth It?"
description: "Usually not first. On 370 questions, a reranker used as it comes gained more than fine-tuning an embedding model did in a small test."
importance: 8
category: agentic programming
---

**Usually not as the first step.** Try a better model as it comes, measure how many questions are still missed, and fine-tune only if that gap is worth it.

## Rerankers as they come

370 questions about one deal room, 2,600 files and 186,769 passages. BM25 finds 100 passages, and the reranker puts them in a new order. Is the right one in the top 10?

| Reranker               |  Top 10 | Seconds per question |
| ---------------------- | ------: | -------------------: |
| None, BM25 alone       |     65% |                      |
| ms-marco-MiniLM-L6-v2  |     67% |                 0.06 |
| Qwen3-Reranker-0.6B    |     66% |                 0.64 |
| mxbai-rerank-large-v2  |     69% |                 0.88 |
| Qwen3-Reranker-8B      |     70% |                 3.77 |
| Qwen3-Reranker-4B      |     71% |                 2.43 |
| **bge-reranker-v2-m3** | **71%** |             **0.18** |

The bigger models were slower and not better. A reranker can only sort what the search found, and BM25 had the right passage in its first 100 for 81% of the questions. That is the ceiling here.

## Embedding models as they come

| Search                       |  Top 10 | Top 100 |
| ---------------------------- | ------: | ------: |
| BM25                         |     65% |     81% |
| **BM25 and bge-m3 combined** | **68%** | **85%** |
| Qwen3-Embedding-0.6B         |     58% |     81% |
| bge-m3                       |     60% |     79% |
| all-MiniLM-L6-v2             |     44% |     68% |

None of them beat plain keyword search alone. Combined with it, bge-m3 did, again without any training. The right passages were matched by words, which favors BM25 a little.

## What fine-tuning gained

A small test on dental plan documents: bge-base, 78 training questions from one PDF, 41 test questions from another.

| Measure  | Before | After |
| -------- | -----: | ----: |
| Recall@5 |  64.6% | 68.7% |
| MRR@10   |  72.6% | 72.7% |
| nDCG@10  |  67.7% | 70.0% |

It is one run and 41 questions, too few to be sure of a gain. The top result hardly moved.

The two tables use different documents, so they can't be compared directly. They do show the order of effort: the reranker needed no training data at all.

## What could it win at most?

Count the misses before training anything. With BM25 and the best reranker:

| Out of 370 questions           | Missed | What would help                    |
| ------------------------------ | -----: | ---------------------------------- |
| Right passage not found at all |     69 | A better search, or its embeddings |
| Found, but below the top 10    |     38 | A better reranker                  |

A fine-tuned reranker could win 38 questions at the very most.

## When it is worth it

1. You already use a good model as it comes, and combined it with keyword search.
2. You read 20 of the misses, and they are real misses and not errors in the answer key.
3. You have hundreds of real questions, with **wrong passages that look right**. Easy wrong passages teach nothing.
4. Whole documents are set aside for testing, and the gain holds over several runs.

If one of these is missing, do that first. [The test](https://github.com/dougc333/geha/tree/main/finetuning) · [The search comparison](https://github.com/dougc333/dealroom/tree/main/search_app)

{% assign more = site.posts | where: "topic", "finetuning_retrieval" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
