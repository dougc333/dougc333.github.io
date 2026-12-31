---
layout: page
title: "Deep Dive into GEHA Policy Extraction"
description: "One drug policy, two extractors, a JSON file you can query with SQL, and a harness that rebuilds it without an LLM."
img: assets/img/agentic/policy-review.png
importance: 20
category: agentic programming
---

A coverage policy says which drugs a plan pays for, which one to try first, and which billing code to use. Most of that is in one table. This page follows one policy, bevacizumab, from the PDF to data you can query.

[Open it in the app](https://dougc333.github.io/geha/corpus/#harness) · [The whole pipeline]({% link _projects/9_agentic_geha_pipeline.md %})

{% include figure.liquid path="assets/img/agentic/policy-review.png" title="The PDF with the boxes of the extracted table, next to the HTML" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Left, the PDF with the boxes of every cell found. Right, the page rebuilt as HTML. The approval records who made it and when.</div>

## The document as JSON

{% include figure.liquid path="assets/img/agentic/policy-spec.png" title="The JSON of page 1" class="img-fluid rounded z-depth-1" zoomable=true %}

[Docling](https://github.com/docling-project/docling) reads the PDF, and the result is saved as one JSON file. For each page it holds the size of the page, a box around each table, and every cell:

```json
{
  "row": 1,
  "column": 3,
  "row_span": 1,
  "column_span": 1,
  "header": false,
  "text": "Q5107",
  "bbox": [294.7, 353.3, 324.7, 362.2]
}
```

The box is what makes a review possible. Any value can be shown on the page it came from. For 35 policies there are 103 tables and 2,134 cells.

## The table, stored apart from the text

{% include figure.liquid path="assets/img/agentic/policy-table.png" title="The table rebuilt from the JSON" class="img-fluid rounded z-depth-1" zoomable=true %}

With plain chunking, this table becomes text in the middle of a page. A long table is cut in two, and the second half has no column names. A search for "preferred bevacizumab" then finds eight rows that all look alike.

Stored as rows and columns, it answers exactly:

```sql
SELECT drug, code FROM drugs
WHERE policy = 'bevacizumab' AND preference = 'Preferred';

-- Bevacizumab-bvzr (Zirabev) | Q5118
```

| Question                                     | Chunks                      | SQL                                   |
| -------------------------------------------- | --------------------------- | ------------------------------------- |
| What does the policy say about step therapy? | **Good.** It's in the prose | Can't answer                          |
| Which drug is preferred?                     | May pick the wrong row      | **Exact**                             |
| Which policies use code J9999?               | Finds some of them          | **All: bevacizumab and bendamustine** |
| How many drugs are non-preferred?            | Can't count                 | **64 of 91**                          |

So keep both: chunks for the text, and tables for the facts.

### Clean the values first

I loaded the preference tables of 16 policies, 91 rows. The column should have two values. It had seven:

`Preferred` · `PREFERRED` · `Non-Preferred` · `Non-preferred` · `Non- Preferred` · `Non - Preferred` · `Non- Preferred**`

The query above, run over all the policies, returns 24 preferred drugs. There are 27. **Nothing says that three are missing.** Keep the printed text, and add a second column with the clean value.

## Two extractors

Each PDF is read twice, by tools that work differently:

|                      | Docling                       | PyMuPDF and our harness                           |
| -------------------- | ----------------------------- | ------------------------------------------------- |
| How it finds a table | Small models look at the page | Code follows the printed lines and text positions |
| Gives                | Tables and cells with boxes   | The whole page as HTML, and boxes                 |
| Goes wrong on        | Lists that look like tables   | Tables without lines, pages without text          |

They fail in different places, so a disagreement is worth a look. On 176 pages with text, they found the same number of tables on **170**. Among the other 6: Docling took a table of contents for a table, twice, and it missed the end of a table that continued on the next page.

Agreement isn't proof. Both can be wrong in the same way, and that is why a person still approves.

## The same result, without an LLM

{% include figure.liquid path="assets/img/agentic/policy-provenance.png" title="The provenance of page 1" class="img-fluid rounded z-depth-1" zoomable=true %}

The **harness** is the code that builds the page. The **spec file** says what the result must look like: which headings, which tables, and how many words may differ. The spec checks the result. It doesn't create it.

Each page also records where it came from: a fingerprint of the PDF, the code, the spec and the HTML, and the version of the library. If one of them changes, you know.

| Check on 181 pages                                | Pages |
| ------------------------------------------------- | ----: |
| Built by code, 0 LLM calls                        |   176 |
| Rebuilt later, and identical                      |   176 |
| Passed the check against the spec                 |   169 |
| Made once by an LLM, because the page is an image |     5 |

The 7 that failed are the useful part. Five are pages of the infertility policy where the HTML holds words that aren't in that place in the PDF, and two are missing links.

**The version matters too.** A newer PyMuPDF finds some of these tables differently, so the version is fixed. "No LLM" doesn't mean reproducible by itself. You have to pin everything that can change.

## Why not let an LLM read it?

It can, and for the 5 image pages it did. The problem comes at the second run:

- The same page may come out slightly different, and you have to review it again.
- A changed billing code looks as confident as a right one.
- Every rerun costs the full price. Here a rerun is free.

So the model is used once, where code can't read the page, and its result is saved and checked like the others. [More on that]({% link _projects/9_agentic_deterministic_code.md %}).

## What is still open

- The specs were drafted by the harness itself from its own output, and are marked as not yet reviewed. They catch a **change**, and not a mistake that was there from the start.
- The checks compare words. They don't notice a right word in the wrong column. The boxes and the second extractor help with that.
- The app has no SQL search yet. The query on this page ran on its JSON files.

[The harness and specs](https://github.com/dougc333/geha/tree/main/crawl_dir/coverage_tables) · [Tables that cross a page]({% link _projects/9_agentic_page_breaks.md %}) · [Schema and layout]({% link _projects/9_agentic_schema_layout.md %})

{% assign more = site.posts | where: "topic", "policy_extraction" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
