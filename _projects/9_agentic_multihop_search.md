---
layout: page
title: "Multi-Hop Email Search vs Beam Search and MCTS"
description: "One trail of three searches, several trails at once, or a tree that learns where to look. Measured on 201 facts, they are closer than expected."
importance: 10
category: agentic programming
---

Some questions need more than one search. The first email names a contract, the contract names an amendment, and the amendment has the date. Each step is a hop.

| Method          | How it works                                                            | Suits                                 |
| --------------- | ----------------------------------------------------------------------- | ------------------------------------- |
| **Multi-hop**   | One trail. Search, read, decide what to search next, stop after 3 hops  | One question with one answer          |
| **Beam search** | Several trails at once. Keep the best few after each round              | Finding many separate things          |
| **MCTS**        | A tree. Try branches, score them, and go back to the ones that paid off | A budget too small to look everywhere |

Email suits the simple method. A thread already links its messages, and names, dates and subjects are good words to search for. The question also tells you when you are done.

## Measured on a data room

A review of a data room has no single question. The test: 201 facts from 75 issues, in 2,600 files. How many are among the first passages found? This is search only, with fixed rules and no model.

| Method      | In the first 10 | In the first 100 |
| ----------- | --------------: | ---------------: |
| One search  |             45% |              69% |
| One trail   |             45% |              72% |
| Beam search |             45% |          **75%** |
| MCTS        |             45% |          **75%** |

- **In the first 10 they are the same.** The extra searches only add passages further down.
- **Beam search and MCTS tie.** For the 38 issues that need two or more files, they reach 63% and 64%, against 59% for one search.

## As agents

The same methods with a model, on a small room with 13 files and 50 criteria, one run each:

| Method          | Score | Time   |
| --------------- | ----: | ------ |
| Read everything | 32/50 | 15 min |
| Beam search     | 30/50 | 10 min |
| MCTS            | 27/50 | 19 min |

In a room this small, reading everything won. MCTS spent 11 of its 14 findings on one topic, because its reward paid for large dollar amounts and the same loan kept earning them. These are single runs, so small differences mean little.

## Which one to use

1. **One question:** multi-hop with a small limit.
2. **A room small enough to read:** read it all.
3. **A large room:** beam search. It is simpler than MCTS, runs in parallel, and found as much here.
4. **MCTS:** only with a reward you have tested, because it will chase whatever you pay for.

I haven't scored multi-hop email search on its own benchmark yet, so the first row of advice comes from how it works and not from a measurement.

[Search code and results](https://github.com/dougc333/dealroom/tree/main/search_app)

{% assign more = site.posts | where: "topic", "multihop_search" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
