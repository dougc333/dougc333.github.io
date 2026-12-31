---
layout: page
title: "Bounding Boxes, Automatic and Manual: From a Box to an Approved Table"
description: "Draw a box or let a model do it, write down what the chart says, turn it into a table, and approve it."
img: assets/img/agentic/bbox-app.png
importance: 6.5
category: agentic programming
---

A chart in a PDF is useless to a search until its numbers are in a table. The way there has four steps: draw a **box**, write a **spec**, make the **table**, and **approve** it. This page follows one report through all four, a 29-page benefits study by EY and LIMRA.

{% include figure.liquid path="assets/img/agentic/bbox-app.png" title="The review app with a box on page 3" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The review app. The box is red, and the right side shows the regions and the spec of the page.</div>

**[Try the last step: three figures, their specs and their tables]({{ '/assets/html/figure-tables.html' | relative_url }})**

## 1. The box: by hand or by a model

| Way                             | How                                                                | Best for                          |
| ------------------------------- | ------------------------------------------------------------------ | --------------------------------- |
| **By hand**                     | Drag from corner to corner. It saves by itself                     | A few pages, or a last correction |
| **Auto-box one page**           | A button sends the page to Claude, which returns all boxes at once | Most pages                        |
| **Auto-box the whole document** | The same from the command line, for every page                     | Long documents                    |
| **A model with a mouse**        | Claude draws a box in the app, looks at it, and corrects it        | Difficult pages. Slow, many calls |

All four write the same file, so you can start with a model and finish by hand. A box from a model is purple and marked `"source": "llm"`. Run it again, and it skips regions that already have a box. **Redo** replaces the model's boxes, and never one drawn by a person.

{% include figure.liquid path="assets/img/agentic/bbox-page-9.png" title="A box around a bar chart on page 9" class="img-fluid rounded z-depth-1" zoomable=true %}

```json
{
  "id": "page-009-region-60555241",
  "kind": "figure",
  "label": "Figure 1",
  "x1": 2.623,
  "y1": 14.273,
  "x2": 966.776,
  "y2": 552.311
}
```

The numbers go from 0 to 1000, and not in pixels. So the box still fits when the page is drawn larger. To get the place in the PDF, multiply by the size of the page and divide by 1000.

I haven't measured the two new automatic ways on this report yet. All 24 boxes in the file are from before. Treat a box from a model as a proposal.

## 2. The spec: what the chart says

{% include figure.liquid path="assets/img/agentic/bbox-stages.png" title="The five stages of making a spec" class="img-fluid rounded z-depth-1" zoomable=true %}

The box says **where**. The spec says **what**: the type of chart, the names, and the values. Page 9 becomes this, shortened to two bars:

```json
{
  "id": "fig5",
  "label": "Figure 5",
  "title": "Employees value a range of benefit offerings.",
  "box_pt": [28, 25, 590, 415],
  "chart": {
    "type": "hbar",
    "categories": [
      { "label": "Medical insurance", "values": [78], "color": "#2DB757" },
      { "label": "Life insurance", "values": [50] }
    ]
  }
}
```

Nine chart types cover the whole report: pie, two kinds of bars, heat map, big numbers, partly filled circles, a wheel, quotes and steps.

### The button doesn't read the picture

**Generate specs** sounds as if it looks into the box. It doesn't. It turns the box into PDF points, and takes the content from an **earlier run** that already read this page. It only understands a numbered list, so of 21 specs it made one, page 3. The other 20 were written once by Claude.

Claude also set its own boxes in those specs. They aren't the boxes in the app, and nothing compared the two. Step 4 does that now.

### The check

Every word and every percentage in the spec must be printed in the PDF, inside the box of the spec. No model is needed for that, because a PDF knows its own words. Change 74 to 75 in a spec, and the page is refused.

## 3. The table: made by code

Each chart type has one rule for turning into rows and columns:

| Chart         | One row for each | One column for each |
| ------------- | ---------------- | ------------------- |
| Pie           | Answer           | Pie, such as a year |
| Bars          | Bar or group     | Color in the legend |
| Heat map      | Row              | Column              |
| Big numbers   | Label            | Just one            |
| Quotes, steps | Quote or step    | Text                |

{% include figure.liquid path="assets/img/agentic/bbox-tables-ui.png" title="The tables page with the figure, the spec and the table" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">A separate page shows the figure, the spec and the table together. That is what you need to compare them by eye. The approvals here are from a demo.</div>

The report gives 27 tables: 23 with numbers, and 4 with text. No model is called, so the same spec always gives the same table.

Each table has two forms. **One row per item** is for reading. **One row per number** is for searching:

| page | figure    | row                              | column | value |
| ---: | --------- | -------------------------------- | ------ | ----: |
|   23 | Figure 17 | A carrier that works well with … | 2021   |    66 |
|   23 | Figure 17 | A carrier that works well with … | 2025   |    74 |

**Some numbers aren't printed.** In one chart the small pieces have no label. 36 values were measured from the drawing, and 8 come from circles that are partly filled. The table marks them with `~`, because "about 5%" and "5%" aren't the same.

## 4. The gate: from draft to approved

The app had no approval. Worse, it said **"Reviewed spec exists"** as soon as a file was there, even if nobody had looked at it. So I added a button and a gate.

{% include figure.liquid path="assets/img/agentic/bbox-gate-blocked.png" title="The gate refuses page 25" class="img-fluid rounded z-depth-1" zoomable=true %}

It caught something on the first day. The spec of page 25 has three figures, and one of them had no box. The button stays off until someone draws it.

| Refused                                           | Only a warning                            |
| ------------------------------------------------- | ----------------------------------------- |
| A figure without a box, or a box without a figure | Words that lie outside the box            |
| A word or percentage that isn't in the PDF        | Values that were measured and not printed |
| No table can be made                              | Content that was read from a picture      |

8 of the 21 pages have a warning. On page 14 the box in the app cuts off a value, "6%". If the box had been used to read the chart, that number would be gone, and nothing would have said so.

### The folders

```text
crawl_dir/raw/research/<document>.pdf              bronze: the PDF, never changed

bounding_box/annotations/research/<document>/      silver: work in progress
├── figure-bounding-boxes.json                     the boxes
├── figure-specs/page-009.json                     one spec for each page
└── figure-approvals.json                          who approved what

crawl_dir/reviewed/research/<document>/<sha>/      gold: approved
├── manifest.json                                  the proof
├── source.pdf
├── specs/
└── tables/                                        JSON, CSV and HTML
```

- **The path is the status.** A program that may only use approved data reads one folder.
- **`<sha>`** is the start of the PDF's fingerprint. A new version of the PDF gets a new folder, and the old approval doesn't carry over.
- **Gold is all or nothing.** It is written when the last page is approved, in one step.

### What an approval looks like

{% include figure.liquid path="assets/img/agentic/bbox-gate-promoted.png" title="The document is promoted" class="img-fluid rounded z-depth-1" zoomable=true %}

After the last page, `manifest.json` in the gold folder says:

```json
{
  "document_id": "ey-limra-workforce-benefits-study-final-2025",
  "source_sha256": "0bca64bef794a9d3…",
  "promotion_status": "promoted",
  "promoted_at": "2026-12-31T21:13:01Z",
  "gate": { "boxed_pages": 21, "approved_pages": 21, "failed_checks": 0 },
  "pages": {
    "23": {
      "approved_at": "2026-12-31T21:12:58Z",
      "approved_by": "demo",
      "warnings": 1,
      "tables": ["page-023-fig17"]
    }
  }
}
```

This one is from a test on a copy, with "demo" as the name. The real document isn't approved yet.

Each approval also keeps a fingerprint of the boxes and of the spec. **Change one of them later, and the approval ends.** Take one back, and the document leaves gold.

## What the gate doesn't do

- **It doesn't know which number belongs to which name.** Swap 66 and 74, and both are still printed on the page. That is what the person is for.
- **It doesn't know who you are.** The app has no login. The name is what someone typed.
- **Someone has to respect it.** The rule was that only one program writes to gold. Now several do. That works while each one leaves the folders of the others alone, and one shared gate would be better.

[The code](https://github.com/dougc333/geha/tree/main/bounding_box) · [How models propose boxes]({% link _projects/9_agentic_bounding_boxes.md %}) · [The chart that lost its colors]({% link _projects/9_agentic_chart_layout.md %}) · [Bronze, silver and gold]({% link _projects/9_agentic_geha_pipeline.md %})

{% assign more = site.posts | where: "topic", "box_to_table" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
