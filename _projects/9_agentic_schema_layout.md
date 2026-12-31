---
layout: page
title: "Schema and Layout in Document Understanding"
description: "Layout says where things are, schema says what they mean. A table can have a perfect layout and still be useless."
img: assets/img/datapipeline/part3_cover_ingestion.png
importance: 3.5
category: agentic programming
---

Every page has a layout and a schema.

- **Layout** is where things are: boxes, rows, columns, reading order.
- **Schema** is what they mean: this column is a billing code, this number is in millions.

| Content | Layout                                   | Schema                                            |
| ------- | ---------------------------------------- | ------------------------------------------------- |
| Text    | Reading order, headings, page footers    | Sections, lists, links                            |
| Tables  | Table box, column edges, merged cells    | Headers, units, number of columns and rows        |
| Figures | Figure box with title, legend and source | Chart type, series, categories and printed values |

## Right layout, lost schema

{% include figure.liquid path="assets/img/datapipeline/part2_datapipeline_header_error.png" title="A table whose headers became 0, 1 and 2" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">A table from a drug coverage policy. The headers became 0, 1 and 2.</div>

Three columns, three rows, and nothing in the wrong place. But the column names are gone, so nothing says that `Q5129` is a billing code. A search for "billing code for Vegzelma" has no header to match.

## Right schema, lost layout

Financial tables have the opposite problem. In Microsoft's 2026 annual report, "Less than 12 Months" stands above two columns, "Fair Value" and "Unrealized Losses". Flatten it, and there are two columns called "Unrealized Losses" with no way to tell them apart.

The layout has the answer: a thin printed rule under the group shows which columns it covers. Code can read that rule and name the column "Less than 12 Months Unrealized Losses".

## Store both in a spec file

A spec file holds one table: its cells, merged cells, headers, the boxes on the page, and a fingerprint of the PDF. The next time, code builds the table from the spec and no model is needed.

On three annual reports with 210 tables:

| Read by                          |  Tables |
| -------------------------------- | ------: |
| Spec files, no model             | **192** |
| Another reader in code, no model |       4 |
| A model                          |      14 |

Before the spec files, 99 tables went to a model.

## Check them separately

| Check   | Question                                              | Catches                                              |
| ------- | ----------------------------------------------------- | ---------------------------------------------------- |
| Words   | Is every word and number of the PDF there, unchanged? | A value that is missing, changed or invented         |
| Columns | Does each number stand under its own header?          | A number that is right but stands in the wrong place |

One check isn't enough. Swap two numbers in a row, and the word check still passes, because every number is there.

In 43 tables the two together caught every mistake planted on purpose: changed digits, swapped numbers, shifted headers, an invented note, a dropped row. They need the PDF's own text, so a scanned table still goes to a person.

[The code](https://github.com/dougc333/geha/tree/main/temporal_crawler) · [The same split on a form]({% link _projects/9_agentic_ocr_schema_error.md %})

{% assign more = site.posts | where: "topic", "schema_layout" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
