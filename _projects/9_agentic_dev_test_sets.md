---
layout: page
title: "Generating Dev and Test Sets with an LLM"
description: "Three ways to make questions with known answers, and how each one fools you."
importance: 13
category: agentic programming
---

Writing test questions by hand is slow, so let something else write them. The question is what, because the source of the questions decides what the score means.

| Made from             | How the answer is known              | Weak point                                     |
| --------------------- | ------------------------------------ | ---------------------------------------------- |
| The data, by code     | Code reads it from the database      | Questions sound like the database              |
| An answer key         | A rule finds the passage that has it | Facts that no single passage holds are dropped |
| A document, by an LLM | The LLM writes both                  | The question reuses the words of the passage   |

## Generated questions are too easy

A search agent over a provider directory, with fixed rules:

| Questions                                 |      Right |
| ----------------------------------------- | ---------: |
| Easy, made by code                        | 308 of 320 |
| Harder, made by code                      |  40 of 134 |
| Everyday questions, as a person would ask |    1 of 15 |

The first score says the agent is finished. The last one says it hasn't started. Real people leave things out, misspell cities, and name a disease where the data has a specialty. So ask for those on purpose: missing details, wrong assumptions, follow-ups, and questions with no answer.

## Tuning wears a set out

A search was tuned on 273 practice questions and found about 95% of the right providers. On new questions, with almost the same settings, it found 26%. Plain keyword search found 57%.

What helped was more questions than you tune on, 7,800 new ones, half of them from states that were kept apart. Then each change was tested alone. Two survived, and the score rose to about 80%.

## Split by document

If two chunks of one document are on both sides, the test measures memory. Split by whole documents, or whole states, or whole data rooms.

| Set      | What it is for     | Who may look         |
| -------- | ------------------ | -------------------- |
| Practice | Finding and fixing | Anyone               |
| Test     | Checking a change  | Scores only          |
| Locked   | One final number   | Nobody until the end |

Reading the misses of the test set and fixing them turns it into a practice set. That happens quietly.

## LLMs are better at making mistakes on purpose

Take a table that is known to be right, and have a model damage it: change a digit, swap two rows, shift a header, add a note. Now you have a labeled bad set for free, and it tests the **checker** instead of the reader.

- Two checks on extracted tables caught every planted mistake in 43 tables.
- A model used as a judge caught 60 of 60, after its instructions were made stricter.

The damage must look like real errors. Training a small model on pages damaged by our own program cut its errors by 73% on similar pages. On 100 real hard pages, only 31 passed the code checks, up from 11.

## Keep a person in it

Have a person write 20 questions the way they would ask them, and check a sample of the generated answers. The rule that finds "the right passage" is wrong sometimes, and then the score punishes a right answer.

{% assign more = site.posts | where: "topic", "dev_test_sets" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
