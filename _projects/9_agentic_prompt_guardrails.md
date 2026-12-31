---
layout: page
title: "Prompt Guardrails to Prevent Hallucination"
description: "What an instruction in the prompt stopped, what it did not stop, and which checks belong in code."
importance: 1
category: agentic programming
---

A prompt guardrail is a rule written in the prompt: use only these filenames, cite the page, say when something is missing. It costs nothing to add. It also can't be enforced, because the model decides whether to follow it.

## One rule, before and after

The dealroom agent once reported `2023 Audited Financials.xlsx`, a file that never existed. After that run, this line went into its prompt:

> Use ONLY exact filenames from DATA ROOM MANIFEST (never guess or invent filenames).

| Run                | Rule in the prompt | What the agent made up                                     |
| ------------------ | ------------------ | ---------------------------------------------------------- |
| The first failure  | No                 | A filename, reported as a critical red flag                |
| Later run, SQL     | Yes                | A category in its SQL, and checks of files it never opened |
| Later run, reports | Yes                | The results of three SQL queries that it never ran         |

The agent invented no filenames in the two later runs. It invented other things, which the rule didn't mention. Three runs are too few to say how well the rule works.

## Where prompts did help

- **Ask for less.** Telling the visual check to compare only the text, and to ignore fonts and spacing, removed errors that weren't errors.
- **Give the layout and the schema.** A form or table prompt that names the boxes and the columns leaves less to guess. [More on layout and schema]({% link _projects/9_agentic_schema_layout.md %}).
- **Give a judge strict instructions.** With stricter instructions, a model that judged extracted tables caught 60 of 60 mistakes planted on purpose.

## What belongs in code

| Rule                                 | In the prompt  | In code                                           |
| ------------------------------------ | -------------- | ------------------------------------------------- |
| Use only real filenames              | A reminder     | Look the name up, and return the closest real one |
| Quote the document                   | A reminder     | Refuse a finding whose quote isn't in its file    |
| Don't claim checks you didn't make   | Often ignored  | Compare the report with the tool calls            |
| Don't drop the task when chat is cut | Can't be asked | Keep the task in place                            |

Use the prompt to make mistakes rarer, and code to stop the ones that are left. [How the filename was invented]({% link _projects/5_agent_hallucinations.md %}).

{% assign more = site.posts | where: "topic", "prompt_guardrails" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
