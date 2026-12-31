---
layout: page
title: "Ingesting Word, Excel and PowerPoint Files"
description: "They are zip files of XML, so read the XML. Converting them to PDF or plain text throws away what you need most."
importance: 11
category: agentic programming
---

A `.docx`, `.xlsx` or `.pptx` file is a zip archive of XML. Reading order, tables, formulas and notes are all stored in it. Converting it to a PDF first turns that back into ink on a page, and then you have to guess it again.

## Word and PowerPoint

1,221 files from the data rooms, read with different tools. The truth is every word stored in the file.

| Tool, 660 Word files               | Normal text | Words in tables | Seconds per file |
| ---------------------------------- | ----------: | --------------: | ---------------: |
| Our own XML reader                 |      100.0% |          100.0% |             0.03 |
| python-docx, paragraphs and tables |       99.9% |           99.9% |             0.08 |
| pandoc                             |       99.9% |           99.9% |             0.33 |
| MarkItDown                         |       99.9% |           99.9% |             0.80 |
| **python-docx, paragraphs only**   |       99.9% |          **0%** |             0.03 |

The last row is the common mistake. `document.paragraphs` is the first thing most examples show, and it silently skips every table. No error, and the text looks fine.

All four PowerPoint readers got all the text in 561 files.

**Decide on purpose what to do with** headers and footers, comments, speaker notes and tracked changes. Deleted text is still in the file.

## Excel

A sheet isn't text. Cut it into chunks and the numbers lose their headers.

| What you need                   | How to read it                                                |
| ------------------------------- | ------------------------------------------------------------- |
| Which workbook mentions a topic | Search, with one entry per row that repeats the headers       |
| Totals, top 10, filters         | Load the sheet into SQLite and use SQL                        |
| Statements and bridges          | Read a range by its coordinates, with values **and** formulas |
| Errors                          | Recompute each `SUM`, and look for `#REF!` and notes          |

Three things go wrong with SQL on sheets:

- **Total rows are rows.** Summing a column adds the totals again. One sheet gave 53,018.7 where the answer was 5,400.
- **A misspelled column can return 0.** SQLite treats an unknown name in double quotes as text.
- **An empty result isn't an answer.** Return the real values of that column with it. [What an agent did with one]({% link _projects/5_agent_hallucinations.md %}).

## The pipeline

```text
file  ->  read the XML  ->  blocks with their place (heading, table row, sheet and cell, slide)
      ->  text to search, sheets to SQLite  ->  count the words against the file
```

The last step costs almost nothing. Compare the words you extracted with the words in the XML, and the 0% above shows up on the first file.

[The test](https://github.com/dougc333/dealroom/blob/main/search_app/extraction.py) · [The Excel tools](https://github.com/dougc333/dealroom/blob/main/tools/xlsx_tools.py)

{% assign more = site.posts | where: "topic", "office_formats" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
