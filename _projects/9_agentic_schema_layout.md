---
layout: page
title: "Schema and Layout in Document Understanding"
description: "Layout says where things are, schema says what they mean. Give both to the model, and check both afterwards."
img: assets/img/datapipeline/part3_cover_ingestion.png
importance: 3
category: agentic programming
---

Every page has a layout and a schema.

- **Layout** is where things are: boxes, rows, columns, reading order.
- **Schema** is what they mean: this box is the shipper, this column is a price in millions.

Most extraction errors come from asking a model for one and leaving it to guess the other.

| Content | Layout                                   | Schema                                            |
| ------- | ---------------------------------------- | ------------------------------------------------- |
| Text    | Reading order, headings, page footers    | Sections, lists, links                            |
| Tables  | Table box, column edges, merged cells    | Headers, units, number of columns and rows        |
| Forms   | Blocks and cells, printed lines          | Field names, and the pattern of each value        |
| Figures | Figure box with title, legend and source | Chart type, series, categories and printed values |

## Reading every character isn't enough

A bill of lading with 79 fields was read by three engines. All three found every expected text. Then each field had to be right **as its own field**:

| Engine          | Text found | Right as a field |
| --------------- | ---------: | ---------------: |
| Claude Opus 5.5 |      79/79 |            79/79 |
| GPT-4o          |      79/79 |            79/79 |
| PaddleOCR-VL    |      79/79 |        **52/79** |

PaddleOCR-VL joined labels and values, such as `OCEAN VESSEL / VOYAGEMERIDIAN LABREA`. It read the characters and lost the schema. This was one page with one run per engine, so it doesn't rank the other two.

## Turn both into a spec file

A spec file stores the layout and the schema of one table: cells, headers, boxes on the page, and a fingerprint of the PDF. Code reads it, so no model is needed the next time.

On three annual reports with 210 tables:

| Read by                          |  Tables |
| -------------------------------- | ------: |
| Spec files, no model             | **192** |
| Another reader in code, no model |       4 |
| A model                          |      14 |

Before the spec files, 99 tables went to a model.

## Check both afterwards

| Check             | Catches                                              |
| ----------------- | ---------------------------------------------------- |
| Words and numbers | A value that is missing, changed or added            |
| Columns           | A number that is right but stands in the wrong place |

In 43 tables these two checks caught every mistake planted on purpose: changed digits, swapped numbers, shifted headers, an invented note, a dropped row. They need the PDF's own text, so a scanned table still goes to a person.

[The code](https://github.com/dougc333/geha/tree/main/temporal_crawler) · [Forms](https://github.com/dougc333/geha/tree/main/PDF_processing/bill_lading)

{% assign more = site.posts | where: "topic", "schema_layout" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
