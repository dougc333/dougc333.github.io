---
layout: page
title: "How to Specify Layout and Schema for PDF Pages with Embedded Text and Tables, Without LLMs"
description: "The PDF already stores every word and its place. Two kinds of spec file turn that into tables and records."
importance: 17
category: agentic programming
---

A PDF with embedded text already stores every word, its exact position, its font and its size, and every printed line. A model that looks at a picture of the page has to guess all of that again.

So read it with code, and put what differs between documents in a **spec file**.

## First, does the page have text?

Count the characters on each page with PyMuPDF. In 35 drug coverage policies with 258 pages, 251 had clean text. The other 7 had none, because the letters were drawn as shapes or the page was one image. Those 7 need OCR or a model. This page is about the rest.

## Which kind of spec?

| The pages                                      | Spec                    | Example                                           |
| ---------------------------------------------- | ----------------------- | ------------------------------------------------- |
| Every table is different                       | One spec per **table**  | 210 tables in three annual reports                |
| The same design repeats for thousands of pages | One spec per **layout** | 3 specs for 358,728 pages of provider directories |

## One spec per table

{% include figure.liquid path="assets/img/agentic/table-spec-boxes.png" title="The boxes of a spec drawn on the page" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The boxes stored in one spec, drawn on page 56 of Microsoft's 2026 annual report. Green is the table, orange the headers, blue the other cells.</div>

Each cell stores its layout and its schema side by side:

```json
{
  "page": 56,
  "bbox": [38.1, 124.3, 558.6, 271.8],
  "rows": 9,
  "columns": 7,
  "cells": [
    { "row": 0, "column": 1, "column_span": 2, "header": true, "text": "Less than 12 Months" },
    { "row": 1, "column": 1, "column_span": 1, "header": true, "text": "Fair Value" }
  ],
  "source": { "file": "microsoft.pdf", "sha256": "5a4b912c…" }
}
```

| Part                    | What it stores                                           |
| ----------------------- | -------------------------------------------------------- |
| **Layout**              | `bbox` of the table and of every cell, `row`, `column`   |
| **Schema**              | `header`, `column_span`, and the units in the first cell |
| **Proof of the source** | `sha256`. If the PDF changes, the spec no longer counts  |

Nobody types this. [Docling](https://github.com/docling-project/docling) proposes the cells. It runs small table models on your own computer, so it isn't free of machine learning, but no LLM is called. The result is then checked against the PDF's text.

Of 210 tables, 192 are read from their specs with no LLM.

## One spec per layout

A provider directory repeats one design for thousands of pages. Here the spec describes the design, not the content:

```json
{
  "layout": "3 columns",
  "recognize": {
    "columns": [
      [43, 224, 405],
      [43, 225, 407]
    ]
  },
  "names": { "style": "bold" },
  "fields": {
    "required": ["name", "address", "zip", "phone", "npi"],
    "optional": ["group", "languages", "hours", "accepting"]
  }
}
```

- **`columns`** says where each column starts, in points from the left. This is also how a page is recognized.
- **`names`** says how a new record starts. In this layout, names are bold. In the California layout they are only larger, so the spec says `"style": "size", "at_least": 7.5`.
- **`fields`** is the schema. A record without a required field is set aside with the reason.

Three of these specs cover 358,728 pages. Of 4,274,197 printed entries, 99.98% pass the checks. A new layout that works the same way mostly needs a new file, and no new code.

## Rules that find the schema

These come from the page itself:

| What is printed                              | What it means                                          |
| -------------------------------------------- | ------------------------------------------------------ |
| A thin line under a header, over two columns | It is a group header. Add its name to both columns     |
| Numbers that end at the same x position      | They are one column                                    |
| A line that starts with `(In millions)`      | The last header line. The other words name the columns |
| A bold line with no numbers                  | A heading for the rows below it                        |

When a line fits no rule, **reject the table**. A wrong header is worse than no table.

## Check it without a model

1. **Words:** every word and number inside the box is in the result, unchanged, and nothing was added.
2. **Columns:** each number stands under its own header.
3. **Schema:** required fields are there, and values fit their pattern, such as 10 digits for a provider number.

## How to start

1. Count the characters per page, and set aside the pages without text.
2. Group the pages by where their columns start.
3. Write one spec for the largest group, and read 10 pages.
4. Compare those with the PDF by eye. Passing the checks isn't proof.
5. Read the whole group, then go on to the next one.

## When it isn't enough

- Scanned pages, and letters drawn as shapes.
- Charts, where the meaning is in the picture.
- Tables with irregular merged cells. 14 of the 210 still go to a model.

[The table specs](https://github.com/dougc333/geha/tree/main/temporal_crawler/specs) · [Schema and layout explained]({% link _projects/9_agentic_schema_layout.md %}) · [Why code instead of LLM calls]({% link _projects/9_agentic_deterministic_code.md %})

{% assign more = site.posts | where: "topic", "pdf_specs" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
