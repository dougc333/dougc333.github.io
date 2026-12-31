---
layout: page
title: "Self-Improving Agents: From -11 to 11 Without Training the Model"
description: "An agent that hunts for claims fraud learns ten lessons from its mistakes. A test decides whether they stay."
img: assets/img/agentic/self-improving-loop.png
importance: 24
category: agentic programming
---

An agent looks for fraud in medical claims. In its first test it found 3 of 13 guilty providers, and accused 14 innocent ones. After five practice cases it found **11 of 13 and accused nobody**. The model is the same. Only a file of ten lessons was added to its prompt.

{% include figure.liquid path="assets/img/agentic/self-improving-loop.png" title="The six steps of the loop and the measured result" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The loop. DeepSeek does the work, a stronger model writes the lessons, and a test decides if they stay.</div>

## What improves, and what doesn't

| Changes                              | Stays the same            |
| ------------------------------------ | ------------------------- |
| `lessons.md`, added to the prompt    | The model and its weights |
| New tools, if a person approves them | The original prompt       |
| How the agent searches, as a result  | The need for answer keys  |

So "self-improving" is a big word for it. The agent doesn't teach itself. A stronger model, Claude Opus, reads its mistakes and writes the advice. The exact name is prompt and tool optimization with a teacher.

## The task

[Synthea](https://github.com/synthetichealth/synthea) makes invented patients and claims, with no fraud in them. A script adds some and keeps the answers:

| Level         | What is hidden among about 4,000 claims                           |
| ------------- | ----------------------------------------------------------------- |
| 1 Obvious     | Prices 6 times too high, 26 visits in one day, visits after death |
| 2 Subtle      | Prices 1.6 times too high, a claim sent again **one day later**   |
| 3 Spread thin | 12 claims over six normal providers                               |
| 4 Unnamed     | Fraud that no tool looks for, such as patients who don't exist    |
| 5 Clean       | **Nothing.** The right answer is "no fraud"                       |

Level 5 matters most. An agent that is sent to find fraud wants to find some.

## The loop

1. **Baseline:** run the five test cases without lessons.
2. **Train:** run five other cases, with other providers, patients and dates, and grade them.
3. **Reflect:** the teacher reads the steps, the report and the grade, and rewrites the lessons. Ten at most, and no names, amounts or dates. Code removes a lesson that has one.
4. **Test:** run the test cases again, with the lessons.
5. **Keep or reject:** the lessons stay only if the score is higher.

The score is the number of guilty providers found, **minus** the innocent ones accused. Without the minus, accusing everybody would win.

## The result

| Test case         | DeepSeek V4 Pro   | With lessons   | Claude Opus 5.5 |
| ----------------- | ----------------- | -------------- | --------------- |
| 1 Obvious         | 1 of 2            | 2 of 2         | 2 of 2          |
| 2 Subtle          | 0 of 2, 5 accused | 2 of 2         | 2 of 2          |
| 3 Spread thin     | 2 of 6, 2 accused | 6 of 6         | 6 of 6          |
| 4 Unnamed         | 0 of 3, 5 accused | 1 of 3         | 3 of 3          |
| 5 Clean           | 2 accused         | nobody accused | nobody accused  |
| **Score**         | **-11**           | **11**         | **13**          |
| **Cost per case** | about $0.08       | about $0.62    | about $1.47     |

**The same loop made Opus no better.** It had 13 of 13 already. With lessons it got 12, so they were rejected. That is the loop working: it can also say no.

**The lessons aren't free.** They tell DeepSeek to check everything, so it read ten times as much and cost eight times more. It is still less than half the price of Opus.

## What a good lesson looks like

> If every screen comes back clean, report no findings rather than forcing a weak accusation.

> High total paid concentrated on a single patient is not fraud by itself.

The ten lessons do three things: look wider, know the innocent explanations, and allow "nothing found". The second and third are why the false accusations went from 14 to 0.

They are plain text. A person can read a line, and delete it.

## A tool that passed its check and made things worse

The loop can also write tools, as small Python functions. No existing tool could see a claim that was sent again the next day, so it wrote one. The check asked: does the tool list the guilty provider? It did. I approved it.

Then the agent used it:

|                               | First tool                   | Second tool       |
| ----------------------------- | ---------------------------- | ----------------- |
| Providers listed              | 6, the guilty one was fourth | 1, the guilty one |
| Listed when there is no fraud | 5                            | 0                 |
| What the agent concluded      | "All of this is daily care"  | Found it          |

The first three on the list were real daily care, such as radiation therapy. The agent read those, decided that the whole list was harmless, and **dismissed the real fraud too**. The tool talked it out of the right answer.

So I took it back, and changed the check. A tool must now put a missed provider in its **top three**. The second tool leaves out treatments that repeat every day.

It did its job, and yet the case as a whole didn't get better: with either tool, the agent missed another provider that it had found without one. That may be chance, with one run each.

Of five tools written, one is in use. Two listed 23 providers on clean data, and one didn't find its own target.

## Don't trust it too far

- **One run per case.** DeepSeek's results change from run to run. A jump of 22 points is large, and the single cells may still be luck.
- **The kinds of fraud are the same** in practice and in the test. Only the people and dates are new. This shows that it learns from known schemes, and not that it finds new ones.
- **The test cases also decide** which lessons are kept. A third set, never used, would give the honest final number. [More on that]({% link _projects/9_agentic_dev_test_sets.md %}).
- **You need the answers.** Real claims don't come with a list of who is guilty.
- **The data is invented.** Real claims hold protected health data, which can't simply be sent to a model outside.

## Build your own

1. Make cases where you know the answer. Include one where the answer is **nothing**.
2. Subtract points for false alarms.
3. Keep the lessons in a file, apart from the prompt.
4. Test on other cases than the ones it learned from, and throw away what doesn't help.
5. Let a person approve new tools, and then test the agent **with** the tool, not only the tool.

[The code, lessons and results](https://github.com/dougc333/geha/tree/main/hapi/self-improving-agents) · [Why and how you need your own harness]({% link _projects/9_agentic_own_harness.md %})

{% assign more = site.posts | where: "topic", "self_improving" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
