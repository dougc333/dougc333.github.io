---
layout: page
title: "Unstructured Parsing Error in a Chart, Fixed by Specifying the Layout"
description: "The parser read every number of two pie charts and lost what they mean. A small layout file brings it back."
img: assets/img/agentic/chart-rebuilt.png
importance: 21.5
category: agentic programming
---

A page of the 2025 EY and LIMRA workforce benefits study has two pie charts. Employers were asked what they prefer: a carrier that works with their technology, or the cheapest product. This is what Unstructured made of it:

{% include figure.liquid path="assets/img/agentic/chart-unstructured.png" title="The Markdown that Unstructured returned" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">All the words and all the numbers are there.</div>

## What is lost

```text
2021
66%
34%
2025
74%
26%
```

66% of **what**? The two answers are listed above, and the numbers below, and nothing connects them. In the PDF the connection is a **color**: grey for one answer, yellow for the other. Color isn't text, so it isn't in the output.

Here you can guess, because the numbers happen to be in the same order as the answers. A language model will guess too, and it won't tell you that it did. With three groups of bars and small labels beside them, the order says nothing.

## Asking a model where the chart is

{% include figure.liquid path="assets/img/datapipeline/ey_bounding_argon.png" title="Boxes that a model proposed for a chart on another page" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Another page of the same report. A model was asked to put a box around the chart, several times.</div>

- **Red, the first try:** a piece of the text.
- **Blue, the next one:** the chart, but it cuts through the title and takes in the page footer.
- **Orange, a later one:** the headline, far away from the chart.

It found the chart and lost it again. More tries aren't a method.

### Who wrote what

{% include figure.liquid path="assets/img/agentic/chart-spec-evidence.png" title="A table with the two kinds of files: the spec from the model and the evidence from the PDF" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Each try left two files: what the model claims, and what the PDF has in that box.</div>

The model (gemini-4-argon) writes the spec. PyMuPDF, a plain PDF library, takes the words out of the same box. Put them side by side for this chart, which has nine percentages:

| Try | What the PDF has in the model's box     | Percentages found, of 9 |
| --- | --------------------------------------- | ----------------------: |
| 1   | A paragraph that happens to mention 57% |                       1 |
| 2   | The question, the bars and the labels   |                   **9** |
| 3   | A piece of the introduction             |                       0 |
| 4   | The same piece                          |                       0 |

The surprise: the model read **all nine numbers correctly in every try**. Only the box was wrong. So if you check the numbers by eye, everything looks fine. The evidence file is what shows that the model is pointing at the wrong place, and a few lines of code can compare the two and keep try 2.

## The fix: write the layout down

The figure gets a small file. It says where the chart is, what kind it is, and which color is which answer:

```json
{
  "label": "Figure 17",
  "question": "Which would you prefer?",
  "box_pt": [28, 127, 590, 470],
  "chart": {
    "type": "pie",
    "series": [
      { "name": "A carrier that works well with your benefit technology platform…", "color": "#747480" },
      { "name": "A carrier with the best-value product…", "color": "#FFE600" }
    ],
    "panels": [
      { "label": "2021", "values": [66, 34] },
      { "label": "2025", "values": [74, 26] }
    ]
  }
}
```

Then code does the rest, without a model:

1. **Check:** every number and label in the file must be printed inside that box in the PDF.
2. **Build:** make the chart and a table from it.

{% include figure.liquid path="assets/img/agentic/chart-rebuilt.png" title="The chart and its table, rebuilt from the layout file" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Rebuilt from the file. Now 66% belongs to an answer and a year, and a search can find it.</div>

## Measured on the whole report

29 pages, 26 figures:

| Method                            | Model calls             | Time                              | Result                                 |
| --------------------------------- | ----------------------- | --------------------------------- | -------------------------------------- |
| A model rebuilds each page        | Up to 6 for every page  | 9 to 13 min for 14 pages          | 2 of 3 runs failed the check           |
| A model rebuilds each chart       | Up to 6 for every chart | 15 min for 16 pages, then stopped | 3 of 16 failed, with an invented label |
| **Layout files, checked by code** | **0**                   | **About 1 min for all 29**        | **All 26 figures passed**              |

## What the check can't see

The numbers must be in the box. The evidence is the truth about the **text** in the box, and not about what a color means. The check doesn't know if the numbers are on the right **answer**. Swap 66 and 34 in the file, and both are still printed there. So a person has to look at the pairs once, next to the page.

The files also have to be written. For this report Claude wrote them, once, and code checked them. That pays off for a report you will process again. For one chart that you read once, look at the picture.

[The layout files](https://github.com/dougc333/geha/tree/main/bounding_box/annotations/research/ey-limra-workforce-benefits-study-final-2025/figure-specs) · [The same parser on a form]({% link _projects/9_agentic_unstructured_errors.md %}) · [Automating the boxes]({% link _projects/9_agentic_bounding_boxes.md %})

{% assign more = site.posts | where: "topic", "chart_layout" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
