---
layout: page
title: "Why and How to Build Your Own Harness"
description: "The harness decides what the model sees and what happens to its answer. Most agent failures we traced were in that part, not in the model."
importance: 15
category: agentic programming
---

A harness is everything around the model: it builds the context, runs the tools, shortens the chat, and decides when the agent is done. A framework gives you one in ten lines. Then something goes wrong, and you need to know what the model saw.

## Four failures that looked like the model

| What it looked like                       | What it was                                                                      |
| ----------------------------------------- | -------------------------------------------------------------------------------- |
| The agent invented a file                 | The harness lost the task when it shortened the chat                             |
| The model gave an empty answer            | It had asked for a tool, in a field the harness didn't read                      |
| The model gave up early                   | It closed its tool call with its own tag, and that was taken as the final answer |
| The agent said there were no such records | A made-up filter returned 0 rows, with no hint that the value doesn't exist      |

None of them gave an error. A better model made them rarer and fixed none of them. [The traces]({% link _projects/5_agent_hallucinations.md %}).

Frameworks have the same gaps. In a test of deepagents, the real filenames were gone in 26 of 26 calls after its Python version shortened the chat. A few lines that pin the names brought back all 26. The test used a stand-in model whose summary left them out, so it shows what happens when the summary fails.

## Why your own

- **You can see the context.** Save the exact messages of every call. Without that you are guessing.
- **You know what must not be lost.** Filenames in one job, ZIP codes in another. A general framework can't know.
- **You can replay a failure.** Save the context, run that step again, and measure the fix.
- **You can put the checks in.** Refuse a finding whose quote isn't in its file.

## How: a small loop

```python
messages = [system, task]
for step in range(MAX_STEPS):
    messages = shorten(messages, keep=[task, names_seen])   # the task never goes away
    save(messages)                                          # exactly what the model gets
    reply = model(messages, tools=TOOLS)                    # the API's own tool calls
    if not reply.tool_calls:
        problems = check(reply, tool_log)                   # files opened? queries run?
        if not problems:
            return reply
        messages.append(problems)
        continue
    for call in reply.tool_calls:
        messages.append(run(call))                          # errors include the real names
```

Build it in this order:

1. The loop, with every call saved.
2. Tools whose errors help: return the closest real names, and the real values when a filter finds nothing.
3. Shortening, tested by forcing it with a tiny limit and a summary that forgets everything.
4. A check of the final report against the tool calls.
5. Limits on steps, time and cost.

## When not to

Use a framework while you are finding out whether the task works at all, or when chats are short. Parallel agents, long pauses and approvals are a lot of work to build, and [Temporal](https://temporal.io/) or a framework does them well. The part to own is small: what goes into the context, and what you accept back.

[The dealroom harness](https://github.com/dougc333/dealroom/tree/main/dealroom_harness)

{% assign more = site.posts | where: "topic", "own_harness" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
