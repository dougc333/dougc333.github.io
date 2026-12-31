---
layout: page
title: "GEHA Case Study: Ingestion Pipeline"
description: "108 insurance PDFs from download to reviewed: bronze, silver and gold, and what each step checks."
img: assets/img/agentic/geha-pipeline.png
importance: 19
category: agentic programming
---

108 public PDFs from a health insurer: plan brochures, coverage policies, benefit guides and forms, 3,263 pages in all. This is how they go from a download to something an agent may answer from.

**[Open the app](https://dougc333.github.io/geha/corpus/)**. It is a read-only copy, with no password.

{% include figure.liquid path="assets/img/agentic/geha-pipeline.png" title="The Pipeline tab with the approved documents" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The Pipeline tab. Each document moves from PDF to chunks to approved.</div>

## Bronze, silver, gold

| Level      | What it means                                | Folder      | Today                       |
| ---------- | -------------------------------------------- | ----------- | --------------------------- |
| **Bronze** | Downloaded, unchanged, with its SHA-256      | `raw/`      | 108 PDFs, 106 unique        |
| **Silver** | Extracted: text, tables and chunks, in a run | `runs/`     | 85 documents, 15,496 chunks |
| **Gold**   | Reviewed and approved                        | `reviewed/` | 34 documents, 208 pages     |

A document is promoted to gold only when every page is approved, there are no structural errors, and the PDF still has the same SHA-256. The files are copied, so a new run can't change what was approved. In the app, the person who starts a run can't approve it.

## 1. Remove duplicates

{% include figure.liquid path="assets/img/agentic/geha-duplicates.png" title="Exact duplicates and near duplicates" class="img-fluid rounded z-depth-1" zoomable=true %}

- **SHA-256** finds identical files. There were 2, and skipping them saves 65 pages.
- **Shingling** finds near duplicates. It cuts the text into runs of 5 words and measures how many two files share. It found 702 pairs.

**Don't delete the near duplicates.** 700 of the 702 pairs differ in something that matters, such as an amount. The 2027 summaries for the FEHB and PSHB high-deductible plans share 87% of their text, and the dollar amounts are different. Mixing them up gives a member the wrong price. They stay as separate documents, and each plan group and year gets its own index.

## 1a. Find out where the pages are

{% include figure.liquid path="assets/img/agentic/geha-pareto.png" title="A few long documents hold most of the pages" class="img-fluid rounded z-depth-1" zoomable=true %}

22 of the 108 PDFs hold 82% of the pages. The 12 longest are all medical plan brochures, of 140 to 168 pages.

My assumption is that most questions go to these brochures, because they hold the benefits, the costs and the rules. There is no log of real questions yet to prove it. So they should be reviewed first.

## 2. Keep the footnotes

{% include figure.liquid path="assets/img/agentic/geha-footnotes.png" title="Footnotes separated from the amounts" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Left, the PDF page. Right, the tables with each footnote separated and linked.</div>

A small raised 1 after `$9` comes out of a PDF as `$91`. Ten benefit guides have 113 tables, 62 of them with footnotes, and **33 amounts** would have been read wrong this way.

The second problem is the scope. Note 1 on page 7 isn't note 1 on page 8. Once a table is cut out of its page, the number means nothing.

So the JSON keeps the mark apart from the text, and the note with its page:

```json
{ "runs": [{ "text": "$9" }, { "mark": "1" }] }
{ "mark": "1", "page": 7, "text": "Cost share is more if using a non-preferred pharmacy." }
```

Then postprocessing replaces the number with its text:

```python
def with_notes(cell, notes, page):
    text = "".join(run.get("text", "") for run in cell["runs"])
    marks = [run["mark"] for run in cell["runs"] if "mark" in run]
    return text + "".join(f" ({notes[page, mark]})" for mark in marks)

# $9 (Cost share is more if using a non-preferred pharmacy.)
```

The first part works today, in the **Guide Footnotes** tab. The replacement isn't connected to the chunks yet, and none of the ten guides has been approved.

How one policy is extracted, with two tools and a check: [the deep dive]({% link _projects/9_agentic_policy_extraction.md %}).

## 3. Cut it into chunks

| Strategy                | How it cuts                                                            | Weak point                    |
| ----------------------- | ---------------------------------------------------------------------- | ----------------------------- |
| Fixed size with overlap | Every N tokens, repeating a little                                     | Cuts through tables and lists |
| Hierarchical            | One chunk for each paragraph, list or table, with its headings         | Many tiny chunks              |
| Hybrid                  | Hierarchical first, then splits the long ones and joins the short ones | Can still split a section     |

This pipeline uses Docling's hybrid chunker, with changes for policies: a section of up to 700 tokens stays whole, a list keeps the line that introduces it, and [a table that crosses a page]({% link _projects/9_agentic_page_breaks.md %}) is joined.

## 4. Approve the chunks and build the index

The **Chunk Review** tab shows the PDF next to its chunks, with a button for good and one for problem. The BM25 indexes are split by plan group and year, 9 in all, with 10,580 passages.

## 5. Turn the policy into a state machine

Search finds a passage. It doesn't decide whether someone is eligible. For that, the rules of a policy become [states and answers]({% link _projects/9_agentic_policy_state_machines.md %}), written in [Lean]({% link _projects/9_agentic_lean_guardrails.md %}) and [reviewed by a person]({% link _projects/9_agentic_lean_review.md %}).

This is done for the eligibility section of one dental brochure. It isn't part of this app yet.

## Which tab does what

| Tab                          | Level          | Question it answers                                |
| ---------------------------- | -------------- | -------------------------------------------------- |
| Directory & Download Review  | Bronze         | Is this the right file, and do we keep it?         |
| Duplicate Hashes & Shingling | Bronze         | Do we have it already?                             |
| Harness / Spec               | Silver         | Do the tables and the HTML match the PDF?          |
| Chunk Review                 | Silver         | Are the chunks good?                               |
| **Pipeline**                 | Silver to gold | **Is every page right? Approving here makes gold** |
| Approved Documents           | Gold           | What has been approved? Read and search only       |

- **Directory & Download Review and Approved Documents** aren't the same. One is about files before extraction, the other about text after review.
- **Pipeline and Approved Documents** show the same 34 documents. Pipeline is where you approve, and Approved Documents is where you read and search the result.
- **Pipeline and Harness / Spec** do overlap. Both have an approve button for coverage policies, and only the one in Pipeline makes gold.

## What isn't gold yet

- **The most important documents.** All 34 gold documents are coverage policies, and most have 3 to 5 pages. None of the long brochures is approved.
- **Most of the reviews were made by code.** 25 of the 34 were approved within about one second by a script that compares the tables with the PDF. That is a good check, and it isn't a person reading. The approval doesn't record who made it, and it should.
- **The search doesn't wait for gold.** The BM25 indexes hold the newest run of each document, approved or not.
- **No chunk has been marked** good or bad yet.

A level only means something if the next step refuses anything below it. The next change is to let the index take gold only, and start the review with the brochures.

[The code](https://github.com/dougc333/geha/tree/main/crawl_dir) · [All the GEHA demos](https://dougc333.github.io/geha/)

{% assign more = site.posts | where: "topic", "geha_pipeline" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
