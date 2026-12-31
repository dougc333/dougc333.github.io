---
layout: page
title: "Fixing Unstructured Parsing Errors"
description: "Unstructured read every character of a bill of lading and lost the rows. The fix runs after the parser and needs no model."
img: assets/img/agentic/bol-rows-staircase-drawn.png
importance: 21
category: agentic programming
---

A bill of lading lists the cargo: one container of apples, one of pears. Unstructured, a parsing service, read all the text correctly. It couldn't tell where the first container ends and the second begins.

## What came back

{% include figure.liquid path="assets/img/agentic/bol-rows-unstructured.png" title="The output of Unstructured, one cell for each column" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Every column became one cell. Two containers, two package counts and two kinds of fruit, with nothing that connects them.</div>

Ask this table how much the pears weigh, and there is no answer in it. An LLM will give you one anyway.

## Why it fails

{% include figure.liquid path="assets/img/agentic/bol-rows-staircase-drawn.png" title="The border between the two rows is a staircase" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The real border between the two rows, drawn by hand.</div>

A parser looks for rows as straight lines across the page. This form has no line between the rows, and the border isn't straight. The second container starts far below the second package count, because the description of the goods takes more space than the number 20.

Cut straight across at any height, and you cut through something that belongs together.

## A second parser, a different error

{% include figure.liquid path="assets/img/agentic/bol-rows-second-parser.png" title="A second parser found four rows" class="img-fluid rounded z-depth-1" zoomable=true %}

This one did find rows, and found **four**. The apples ended up in the second row, next to 19,200 kg. That is the weight of the pears.

This is worse than the first result. It looks like a clean table, and it gives a wrong answer.

| Output        | Rows | Weight of the apples | Looks wrong? |
| ------------- | ---: | -------------------- | ------------ |
| Unstructured  |    1 | Can't be told        | Yes          |
| Second parser |    4 | 19,200 kg, **wrong** | No           |
| On the form   |    2 | 18,500 kg            |              |

## The fix: find the rows in each column separately

The position on the page doesn't tell you the row. The **content** does. In each column something repeats once for each container, so write that down:

| Column      | A new row starts at           | Pattern             |
| ----------- | ----------------------------- | ------------------- |
| Container   | Four letters and seven digits | `^[A-Z]{4}\d{7}`    |
| Packages    | Every line                    |                     |
| Description | "20 PALLETS STC:"             | `^\d+ PALLETS STC:` |
| Weight      | A number followed by KGS      | `[\d,]+ KGS`        |
| Measurement | A number followed by CBM      | `[\d.]+ CBM`        |

Then the first piece of every column is row 1, and the second piece is row 2:

```python
def rows(columns, starts):
    pieces = {name: split(text, starts[name]) for name, text in columns.items()}
    counts = {name: len(p) for name, p in pieces.items()}
    if len(set(counts.values())) != 1:
        raise ValueError(f"columns disagree on row count: {counts}")
    return list(zip(*pieces.values()))
```

The check in the middle matters most. If one package count is missing, the code stops:

```text
columns disagree on row count: container 2, description 2, packages 1, weight 2, measurement 2
```

It doesn't guess which container the 20 belongs to.

## The result

{% include figure.liquid path="assets/img/agentic/bol-rows-boxes.png" title="The boxes of the two rows, at a different height in each column" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The rows found, drawn on the form. The border is at a different height in each column.</div>

{% include figure.liquid path="assets/img/agentic/bol-rows-fixed.png" title="The cargo table rebuilt with two rows" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">A preview of the page rebuilt with one row for each container.</div>

I ran the same code on the text of both broken outputs. **Both gave the same two rows,** and both are right:

| Container   | Packages | Goods        | HS code  | Set temp |    Weight |
| ----------- | -------: | ------------ | -------- | -------- | --------: |
| MRDN4455667 |       20 | FRESH APPLES | 08081080 | +2°C     | 18,500 kg |
| MRDN7788990 |       20 | FRESH PEARS  | 08083090 | +1°C     | 19,200 kg |

The weights and measurements of the first output aren't in my screenshot, so I took those two columns from the form.

For the second parser, the code first puts its four rows back together, column by column. Its rows were wrong, but its columns were right, and the columns are all this needs.

## Check the table as a whole

- **The packages add up** to the total printed at the bottom: 20 + 20 = 40. With a 30 in the second row, the check says `50 != 40`.
- **No container appears twice.**
- **Each value fits its pattern,** such as eight digits for an HS code.

## What the test runs showed

There are 14 saved runs of this form through the whole pipeline. Two of the lessons:

**A text check doesn't see lost rows.** In one run every word was right, and all the fields were right too. But the page we built showed the cargo as one block for each column, just as Unstructured did. A model that compared the picture of the page with the original wrote that the rows "no longer align". Check the words, the fields **and** the page.

**Tell the reviewer what to ignore.** Early runs failed over "Shipper's Ref." instead of "SHIPPER'S REF.", or over spacing. Since then styling is listed apart, and only the text can fail a page.

## Where this works, and where it doesn't

It works for forms you know: the patterns belong to this template. Another carrier's form needs its own patterns, which is one small file and no new code.

It would fail if two columns lost the same row. The counts would agree, and the rows would still be wrong. The total of the packages is there to catch that.

One form and a few runs show that the method works. They don't measure how often a parser fails. Parsers also change, and these screenshots are from December 2026.

[The row rules](https://github.com/dougc333/geha/blob/main/PDF_processing/bill_lading/cargo_row.schema.json) · [The code](https://github.com/dougc333/geha/blob/main/PDF_processing/bill_lading/cargo_row_schema.py) · [The same form with PaddlePaddle OCR]({% link _projects/9_agentic_ocr_schema_error.md %})

{% assign more = site.posts | where: "topic", "unstructured_errors" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
