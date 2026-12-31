---
layout: page
title: "BOL Block Layout, Schema Extraction and LLM as Judge: 100% on Each Cell"
description: "Cut the form into 8 blocks and 31 cells, read one cell at a time, and let a second model compare the result with the page."
img: assets/img/agentic/bol-eight-blocks.png
importance: 21.7
category: agentic programming
---

A bill of lading (BOL) is one dense page: 79 labels and values in 31 boxes. Read the whole page at once, and the text of neighboring boxes gets mixed. The answer is to never read the whole page.

## 1. Cut the page into blocks

{% include figure.liquid path="assets/img/agentic/bol-eight-blocks.png" title="The eight blocks of the bill of lading" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The layout: eight blocks, stored as coordinates. The form is a synthetic sample.</div>

## 2. Cut each block into cells

{% include figure.liquid path="assets/img/agentic/bol-block-2.png" title="Block 2 with its eight cells" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Block 2: eight cells, and each has one label.</div>

The layout file gives every cell a name and a place. The schema says what belongs in it:

| Cell           | Expected                       |
| -------------- | ------------------------------ |
| `shipper`      | Name, address, phone and email |
| `booking_ref`  | Three letters and seven digits |
| `notify_party` | Name, address, phone and email |

The model gets the picture of a block and then of each cell, with the names of the cells. It returns one text for each name. It is asked for the booking number by name, so the number doesn't end up under the shipper.

{% include figure.liquid path="assets/img/agentic/bol-block-2-read.png" title="Block 2 and the text that was read for each of its eight cells" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Block 2 after reading. Each name in brackets is a cell, with the text that belongs to it.</div>

This is the hardest block for a parser that reads line by line. "Fresh Fruit Importers B.V." is there twice, with the same address. Only the cell tells you which one is the consignee, with a phone number in the US, and which one is the notify party, with a number in the Netherlands.

## 3. Score each cell

{% include figure.liquid path="assets/img/agentic/bol-block-4.png" title="Block 4 with a score of 100%" class="img-fluid rounded z-depth-1" zoomable=true %}

| Method                           |  Found, of 79 | Perfect blocks, of 8 |
| -------------------------------- | ------------: | -------------------: |
| Tesseract, block by block        |      68 (86%) |                    3 |
| **GPT-4o, block and cells**      | **79 (100%)** |                **8** |
| Claude Opus 5.5, the same blocks |     79 (100%) |                    8 |

After the text is split into fields, 46 of 46 match the answer key.

**Look closely at block 4.** The form has a short hyphen, and the model wrote a longer dash. The score is still 100%, because it ignores punctuation. That is fine for a notice. It isn't for `+2.0` and `-2.0` degrees, so for numbers compare the exact text too.

## 4. Let a second model judge

The cells are put back together as a page. Then another model gets both pictures, the original and ours, and lists the differences.

**A real catch:** in one run the set temperature came out as `+2 b0C`. The form says `+2°C`. The degree sign had been broken on the way. The judge saw it, only that cell was read again, and in the fourth look the page passed.

**A better layout:** the judge also compared two versions of the layout, and chose the one whose dividing line follows the printed box of the bill of lading number. The other one ran through the empty space beside it.

## The judge needs rules too

Without limits, the first judge was a bad one. The number of errors it found in one run, round after round:

```text
16, 9, 5, 8, 1, 12, 8
```

The page wasn't getting worse. The judge kept finding new things, and some were nonsense. One complaint reads: "Correct 'Netherlands' to 'Netherlands' is correct, no error here."

| Rule                                                | Why                                             |
| --------------------------------------------------- | ----------------------------------------------- |
| Judge text only. Fonts and spacing are listed apart | Styling can never be perfect, so it never ends  |
| Name the evidence on both sides                     | "Netherlands" and "Netherlands" cancel out      |
| Read only the cell with the error again             | A new read of the whole page breaks other cells |
| At most six rounds                                  | Then a person looks                             |

Later runs passed after two to four looks. Not all of them did, and those went to a person.

## What 100% means here

- **One form, one template.** The blocks were set for this layout. Another carrier's form needs its own.
- **One run for each method.** It shows that the method works, and not how often it fails.
- **We knew the answers.** On a new form there is no answer key. Then the rules are what is left: the packages add up, the date is real, the container number has the right pattern.
- **The judge isn't proof.** It can miss an error, or invent one. It decides what a person looks at first.

[The code](https://github.com/dougc333/geha/tree/main/PDF_processing/bill_lading) · [When the rows get lost]({% link _projects/9_agentic_unstructured_errors.md %}) · [When labels and values are joined]({% link _projects/9_agentic_ocr_schema_error.md %}) · [Validating boxes level by level]({% link _projects/9_agentic_recursive_boxes.md %})

{% assign more = site.posts | where: "topic", "bol_judge" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
