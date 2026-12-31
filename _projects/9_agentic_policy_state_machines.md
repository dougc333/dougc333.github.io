---
layout: page
title: "Policy Documents as State Machines, Not Chunks"
description: "Some documents are read and some are followed. Enrollment rules are steps with conditions, so they go into a state machine, not a vector database."
importance: 5
category: agentic programming
---

A coverage policy answers a question from one passage, so it can be cut into chunks and searched. An enrollment guide is different. It is a procedure: each answer decides the next question. Cutting it into chunks loses the order and the conditions.

## The smallest example

What does the dental plan cost? The guide needs two steps:

```text
ZIP code  ->  rate code  ->  premium (plan, status, who is covered)
```

The ZIP table and the premium table are on different pages. A search can return either one, and neither holds the answer. A model that sees both still has to line up rows by itself. As a state machine it is two lookups, and every ZIP code can be tested.

## The enrollment conversation

| State            | What it needs                         | Where the rule comes from             |
| ---------------- | ------------------------------------- | ------------------------------------- |
| Who is asking    | Employee, annuitant, family member    | Eligibility section                   |
| Why now          | Open season, new job, or a life event | Enrollment rules                      |
| Where            | ZIP code, which gives the rate code   | ZIP table                             |
| Who is covered   | Self only, self plus one, or family   | Premium table                         |
| What they need   | Routine care or major work            | Benefits                              |
| Plan and premium | Everything above                      | Lookup, nothing is written by a model |

The model has one job: turn a sentence into one of these facts. The code decides the next state. A missing fact leads to a question and never to a guess.

## Which documents get which treatment

| Document                             | Treatment                                                                                          |
| ------------------------------------ | -------------------------------------------------------------------------------------------------- |
| Coverage policy for one drug         | Chunks and search                                                                                  |
| Benefit and premium tables           | Database rows, looked up by key                                                                    |
| Enrollment, life events, eligibility | State machine, with the rules [checked in Lean]({% link _projects/9_agentic_lean_guardrails.md %}) |

One guide usually needs all three, so sort by section and not by file.

## What it doesn't solve

The state machine is only as good as the facts it is given. The rules can be right and the member misunderstood, so reading the message needs its own tests. I haven't measured this against a chunk-based version of the same chatbot.

[See recorded chats](https://dougc333.github.io/geha/enrollment-agent/) · [The code](https://github.com/dougc333/geha/tree/main/dspy_dental_chatbot)

{% assign more = site.posts | where: "topic", "policy_state_machines" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
