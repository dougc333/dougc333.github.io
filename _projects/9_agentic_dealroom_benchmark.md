---
layout: page
title: "Case Study: Dealroom, a Hard Benchmark and a Poor Tuning Target"
description: "Twelve data rooms with long answer keys. A score tells you how good a report is, and almost nothing about what to change."
importance: 12
category: agentic programming
---

Dealroom reviews a company's documents before a sale and writes a red flag report. The tasks come from the Harvey legal agent benchmark: 12 data rooms with fictional companies, each with a list of facts that a good report must state.

|          | Small room | 11 large rooms |
| -------- | ---------: | -------------: |
| Files    |         13 | 2,600 to 4,061 |
| Criteria |         50 |   438 to 1,114 |

It is a realistic task. That is what makes it hard to tune against.

## Why it is hard to build

- **The answer key is facts, not questions.** For one room, 134 of 504 criteria couldn't be matched to any passage by rule. Many are about something that is **missing**, such as a consent nobody signed.
- **A pass needs the words in the report.** A model can find a problem and lose the point because the memo left out a date.
- **A model does the grading.** Its judgment is part of the score.

## Why it is poor for tuning

**One number hides four different failures.** Tracing the failed checks of a run showed where each fact was lost:

| Label     | Meaning                                                 | What to change  |
| --------- | ------------------------------------------------------- | --------------- |
| Retrieval | The passage was never found                             | Search          |
| Assembly  | All passages were found, but never together in one call | Context         |
| Lost      | A timeout or an unreadable reply                        | Harness         |
| Model     | The model had everything and the report still missed it | Prompt or model |

A change that fixes retrieval can leave the score where it was, because the fact is then lost one step later.

**The spread is as large as the gains.** Six versions scored 27, 30, 31, 32, 33 and 35 out of 50 on the small room, mostly with one run each. In a large room, repeating one model step found 14 criteria that the first run had missed, and missed 8 that it had found. Only a few of the changes could be traced to the documents that had been added.

**Feedback is slow and thin.** A run of the small room took from 6 to 19 minutes. On the first 25 criteria of one large room, three runs scored 0, 5 and 3.

**The small room invites overfitting.** With 13 files and 50 criteria, adding a search for one word fixes a check and teaches nothing.

## What to tune on instead

1. **Test each layer alone.** Search has right and wrong answers and needs no model. 370 questions made from the answer key run in minutes.
2. **Replay one failure.** Save the exact context, and run that step many times. It turned "sometimes invents a file" into 5 of 5 for one model and 0 of 10 for another.
3. **Keep the full benchmark for the end.** Run it several times, on rooms you didn't tune on, and report the spread.

A benchmark is good for comparing finished systems. For finding out what to fix, it is the wrong instrument.

[The code](https://github.com/dougc333/dealroom) · [Making the smaller tests]({% link _projects/9_agentic_dev_test_sets.md %})

{% assign more = site.posts | where: "topic", "dealroom_benchmark" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
