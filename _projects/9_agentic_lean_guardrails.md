---
layout: page
title: "Hard Guardrails and Lean for Policy Documents"
description: "Eligibility rules from a dental plan brochure, written in Lean 4 and proved to match the checker that a chatbot runs."
importance: 2
category: agentic programming
---

A hard guardrail is a check the model can't talk its way past. For a policy document it can go one step further: write the rules in [Lean](https://lean-lang.org/), and prove that the checker follows them.

[Try the simulator](https://dougc333.github.io/geha/simulator/) · [The Lean file](https://github.com/dougc333/geha/blob/main/table_reviewer/chatbot/lean/Eligibility.lean)

## How it is built

The source is the eligibility section of the 2027 GEHA dental plan brochure, two pages and a definition.

1. **State the rules.** One line of Lean for each rule in the brochure, with its page number.
2. **Write the checker.** It takes what the member has said so far, and answers yes, no, or ask.
3. **Prove they agree.** Lean checks the proof. If a rule changes and the checker doesn't, the file no longer compiles.

| What is proved          | In plain words                                                  |
| ----------------------- | --------------------------------------------------------------- |
| `yes_is_right`          | It never says yes to someone the brochure doesn't allow         |
| `no_is_right`           | It never says no to someone the brochure allows                 |
| `asks_only_when_needed` | It asks a question only when the answer could change the result |

The third one matters for a chatbot. "I don't have a health plan" doesn't settle anything, because being eligible for a plan and being enrolled in one are separate facts. The checker asks.

## Every case, not a sample

The same file prints every case, 5,987 in all: 35 for applicants and 5,952 for family members. Any other program, such as the chatbot, can be compared with that list.

The rate tables show why checking everything is worth it. A test of 41,947 ZIP codes found 3,927 where the chatbot had a wrong or missing rate code. After the fix there are none.

## What Lean doesn't check

- **Whether the rules were copied right.** Lean proves that the checker matches the rules as written. A person still compares each rule with the brochure, and [a review page]({% link _projects/9_agentic_lean_review.md %}) makes that quick.
- **Whether the chatbot understood the member.** In 336 test chats about life events, 12 answers were wrong, all from three stories. The mistake was in reading the message, before any rule applied.

So the model only turns words into facts. The rules decide.

{% assign more = site.posts | where: "topic", "lean_guardrails" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
