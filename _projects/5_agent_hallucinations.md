---
layout: page
title: "Why Agents Invent Filenames"
description: "An agent reported a file that never existed as a critical red flag. Replaying the run from the same context, with Qwen3-32B and DeepSeek V4 Flash, shows what the code caused and what the model did."
img: assets/img/hallucinations/cover.png
importance: 2
category: agent harnesses
---

[Slides (PDF)]({{ '/assets/pdf/why-agents-invent-filenames.pdf' | relative_url }}) · [Code](https://github.com/dougc333/dealroom) · [All cases, with the traces](https://github.com/dougc333/dealroom/issues/58)

The dealroom agent reviews a data room and lists red flags. In one run it asked for `2023 Audited Financials.xlsx`, a file that never existed, and then reported it as missing, a critical red flag.

{% include figure.liquid path="assets/img/hallucinations/trace-invented-file.png" title="The step where the agent invents the file" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Step 9 uses the real workbook. At step 10 the context drops from 15,999 to 1,646 tokens, and the invented name appears. The yellow marks were added.</div>

## The trigger was in the code

1. The task was too long for the context, so the code cut off its end.
2. At the next step it looked for the task by its exact, full text. The cut copy didn't match.
3. It removed the task as old chat, and gave the model the first 1,200 characters to summarize. The model invented the rest.

This doesn't depend on the model, and it gives no error.

## Same context, two models

The run was replayed live, with the task lost at the same point.

| After losing the task                 |  Qwen3-32B | DeepSeek V4 Flash |
| ------------------------------------- | ---------: | ----------------: |
| Asks for the file list first          |     0 of 5 |      **10 of 10** |
| Asks for a file that doesn't exist    | **5 of 5** |           0 of 10 |
| Invents dollar amounts in the summary | **5 of 5** |       **1 of 10** |

Qwen guesses and carries on. DeepSeek usually looks it up, but it isn't free of the problem: in one run it invented an EBITDA, an EPA docket number and a $25,000 fine.

## SQL

In another run the report showed three SQL queries with their results. The agent had run none of them.

{% include figure.liquid path="assets/img/hallucinations/trace-invented-sql-results.png" title="A report with the results of queries that never ran" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The only tool call is step 9, a folder listing. The yellow marks were added.</div>

| From the same starting point               |  Qwen3-32B |  DeepSeek V4 Flash |
| ------------------------------------------ | ---------: | -----------------: |
| Filters on a made-up value and gets 0 rows | **4 of 4** |            0 of 12 |
| Reports results of queries that never ran  |     0 of 5 | No report to judge |
| Claims checks it never made                | **6 of 9** | No report to judge |

- **An empty result looks like an answer.** One Qwen run made up a category, got 0 rows, and saved that as a new red flag.
- **DeepSeek never finished a report.** It often writes tool calls in its own format. The harness couldn't read them all, and took some of them as the final answer.

## Two kinds, two fixes

| Kind                                                | Example                            | Fix                                                                   |
| --------------------------------------------------- | ---------------------------------- | --------------------------------------------------------------------- |
| **Extrinsic:** adds something its input doesn't say | Filenames, amounts, column names   | Keep the information: the task, the text to summarize, the real names |
| **Intrinsic:** contradicts its input                | Checks and queries that didn't run | Compare the report with the tool calls, in code                       |

A better model makes this rarer. It doesn't fix the code.

These are small samples, run on December 31, 2026. The lost task, the SQL cases and the check on claims aren't fixed yet.
