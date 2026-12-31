---
layout: page
title: "OCR Forms Schema Error: Example in BOL with PaddlePaddle OCR"
description: "PaddleOCR-VL read every character of a bill of lading, and still got only 52 of 79 fields right."
importance: 3
category: agentic programming
---

A bill of lading (BOL) is the shipping form that says who sends what, on which ship, to which port. PaddleOCR-VL, the OCR model from PaddlePaddle, read one without a single wrong character. Then 27 of its 79 fields were unusable.

{% include figure.liquid path="assets/img/agentic/bol-blocks-2-3.png" title="Blocks 2 and 3 of the bill of lading" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Blocks 2 and 3 of the form, a synthetic sample. Each box holds a small label with its value below.</div>

## The error

The label and the value are on separate lines. The model joined them without a space:

| On the form                                           | What came back                                |
| ----------------------------------------------------- | --------------------------------------------- |
| `OCEAN VESSEL / VOYAGE` over `MERIDIAN LABREA / 124N` | `OCEAN VESSEL / VOYAGEMERIDIAN LABREA / 124N` |
| `SHIPPER` over `FRUTAS DEL SOL S.A.`                  | `SHIPPERFRUTAS DEL SOL S.A.Av. de los Incas…` |

The characters are right. What is lost is where the label ends and the value starts, and that is the schema of a form.

## The usual score hides it

The first test asked whether each expected text appears somewhere in the output, ignoring spaces. All three engines got 100%. The second test asked for the exact value as its own field:

| Block                  | Fields | Claude Opus 5.5 | GPT-4o | PaddleOCR-VL |
| ---------------------- | -----: | --------------: | -----: | -----------: |
| 1. Header              |      7 |               7 |      7 |            7 |
| 2. Parties, references |     24 |              24 |     24 |        **9** |
| 3. Vessel and ports    |      6 |               6 |      6 |        **0** |
| 4. Notice              |      1 |               1 |      1 |            1 |
| 5. Cargo headers       |      5 |               5 |      5 |            5 |
| 6. Cargo table         |     23 |              23 |     23 |           23 |
| 7. Charges             |      6 |               6 |      6 |            6 |
| 8. Issue and signature |      7 |               7 |      7 |        **1** |
| **Total**              | **79** |          **79** | **79** |       **52** |
| Seconds for the page   |        |            35.2 |   14.9 |      **2.5** |

## Why only those blocks

Blocks 2, 3 and 8 have labels above their values, and they were sent in `Table Recognition` mode. That mode joins the lines inside a cell. The cargo table came out right, and so did the blocks sent in plain `OCR` mode.

So it is an error in how the page was asked for, as much as in the model. Plain mode for those three blocks may fix it, but I haven't tested that.

## The fix: a spec of the form

A spec lists each block, its labels, and the pattern of each value. Code then does the splitting:

1. **Find the label,** and take the text up to the next known label. `VOYAGEMERIDIAN` splits at the end of `VOYAGE`, because the label is known.
2. **Match the pattern,** such as a date or a booking number.
3. **Check the whole form:** the packages add up to the total, `THREE (3)` agrees with itself, and the columns have the same number of rows.

In a test with text in the same joined format, the labels split it correctly. The saved Paddle output hasn't been scored again with the spec.

Free text is still a weak point. A name or an address has no pattern to fail, so an error there stays silent.

## What to take from it

- **Score fields, not text.** "Found somewhere on the page" is not a result you can load into a database.
- **The fast model may be good enough.** It was 6 times as fast as GPT-4o, and its errors all had one cause that code can handle.
- **One page, one run per engine.** That is enough to show the problem, and too little to rank the engines.

[The code and results](https://github.com/dougc333/geha/tree/main/PDF_processing/bill_lading)

{% assign more = site.posts | where: "topic", "ocr_schema_error" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
