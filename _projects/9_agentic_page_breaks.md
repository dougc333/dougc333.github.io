---
layout: page
title: "Table Parsing Errors When Tables Cross Page Boundaries"
description: "The second half of the table has no header, so its columns become 0, 1 and 2. The fix is in postprocessing."
importance: 18
category: agentic programming
---

A table starts at the bottom of one page and ends at the top of the next. The parser reads each page on its own, so it returns two tables. The second one has no header.

## The table in the PDF

{% include figure.liquid path="assets/img/agentic/page-break-bevacizumab-pdf.png" title="A billing table that crosses from page 2 to page 3" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">A drug billing table in the bevacizumab policy. Five rows on page 2, three on page 3. The column names are printed only once.</div>

## What the parser returned

{% include figure.liquid path="assets/img/agentic/page-break-bevacizumab-before.png" title="The second half with the headers 0, 1 and 2" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The second half. The column names became 0, 1 and 2.</div>

Every value is right, and there is no error message. But nothing says that `Q5129` is a billing code, and a search for the billing table finds only five of its eight drugs.

## Why it happens

Docling was given the whole PDF. It still finds tables page by page, as if each page were a PDF of its own. Page 3 has a grid with three rows and no header, and that is what it reports. Pandas then fills in column numbers.

Cutting the PDF into single pages yourself has the same effect.

## The fix, in postprocessing

The parser stays as it is. Code runs after it and joins the halves when **all** of these are true:

1. The second table is on the next page.
2. Both are under the same heading.
3. They have the same number of columns.
4. The first table has a header with known names, such as "HCPCS Code".
5. The second has only placeholder names, or a row of data where its header should be.

```python
def same_table(first, second):
    return (
        second.page == first.page + 1
        and second.heading == first.heading
        and second.columns == first.columns
        and known_names(first.header) >= 2
        and (is_0_1_2(second.header) or has_billing_code(second.header))
    )
```

If the header holds a row of data, that row goes back into the table. Then the rows are joined under one header, and the result records both pages and the repair, so a person can check it.

{% include figure.liquid path="assets/img/agentic/page-break-bevacizumab-fixed.png" title="The joined table with eight rows and its own header" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">After the fix: one table, eight rows, the real column names.</div>

## A look-alike: the header that became a row

The same 0, 1, 2 can appear in a table that never crosses a page. This one is all on page 1 of the imetelstat (Rytelo) policy:

{% include figure.liquid path="assets/img/agentic/imetelstat-page-1-pdf.png" title="The preference table on page 1 of the Rytelo policy" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The table in the PDF.</div>

Here the parser did read the header, but as the first **row** of data, under made-up column numbers. The fix is different: move the first row up, if its words are known column names.

{% include figure.liquid path="assets/img/agentic/imetelstat-html.png" title="The extracted table after the header was moved up" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">After the fix. All three saved runs give this same file.</div>

One thing is still missing. The PDF has three notes in the last row of the table, such as "Step Therapy applies". They are in the text of the document, and not in the extracted table.

| What you see                     | Cause                        | Fix                                    |
| -------------------------------- | ---------------------------- | -------------------------------------- |
| 0, 1, 2 over a row of **names**  | The header was read as a row | Move the row up                        |
| 0, 1, 2 over a row of **values** | The table crossed a page     | Take the header from the page before   |
| A **value** as a column name     | The table crossed a page     | Put it back as a row, then do the same |

## Where the fix fails

One failure breaks the rest of the chain. The infertility policy has a code table on pages 20 to 31. Pages 20 and 21 were joined. On page 22 the parser had merged two codes into one, `89290.89291`, so it no longer looked like a billing code. The header wasn't passed on, and pages 22 to 31 stayed as ten separate tables.

A second version doesn't read the words. It uses the position on the page: the first table ends near the bottom, the next starts at the top, and there is no heading between them.

| Table                                   | By words        | By position        |
| --------------------------------------- | --------------- | ------------------ |
| Bevacizumab, pages 2 to 3               | Joined          | Joined             |
| Infertility codes, pages 20 to 31       | Only 20 and 21  | 20 to 30, 161 rows |
| Metabolic surgery codes, pages 58 to 61 | Joined, 56 rows | Not joined         |

Neither one is enough alone. A table that only one of them joins is a good one to show to a person.

## How to catch it

- **Fail on** column names that are only numbers, or that look like a billing code.
- **Look at every table** that starts at the top of a page with no heading above it.
- **Count the rows** in the PDF and in the result, over all its pages.

[The header rules](https://github.com/dougc333/geha/blob/main/geha_processing/tables.py) · [The join](https://github.com/dougc333/geha/blob/main/crawl_dir/src/pipeline/tables.py) · [By position](https://github.com/dougc333/geha/blob/main/coverage_policy_kit/src/coverage_policy_kit/native_extractor.py) · [Schema and layout]({% link _projects/9_agentic_schema_layout.md %})

{% assign more = site.posts | where: "topic", "page_breaks" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
