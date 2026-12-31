---
layout: page
title: "Case Study: Ingesting 500k Pages as a Proxy for 1M+"
description: "4,429 public UnitedHealthcare PDFs with 544,590 pages. Plain code read 79% of the unique pages, and the checks went wrong more often than the reading."
importance: 4
category: agentic programming
---

The corpus is a public collection from UnitedHealthcare: **4,429 files with 544,590 pages, 452,317 of them unique**. The goal was data that can be searched and checked. Work in progress, numbers from December 28, 2026.

## Sort the pages first

| Group                       |  Unique pages | How it is read                                           |
| --------------------------- | ------------: | -------------------------------------------------------- |
| Provider directories        | 359,490 (79%) | Plain code                                               |
| Drug lists                  |   35,637 (8%) | Plain code                                               |
| Benefits, policies, reports |   31,447 (7%) | Plain code, then Claude Opus for 718 hard pages          |
| Handbooks and other text    |    9,061 (2%) | Code and several models                                  |
| Not read                    |   16,682 (4%) | Flyers, figures, forms, covers and indexes of drug lists |

Three layouts cover 99.8% of the directory pages, so code can read them. At the measured price for hard pages, Opus would have cost an estimated $19,000 to $38,000 for that group.

## Speed

| Step, on one Mac, no model             | Result                    |            Time |
| -------------------------------------- | ------------------------- | --------------: |
| Read and check 358,728 directory pages | 4,274,197 printed entries |      69 minutes |
| Join the entries into providers        | 642,386 providers         |      13 minutes |
| Build the search index                 | 1,415,724 entries         | under 3 minutes |

### The same pages with Docling

| Reader for the 358,728 pages  | Pages a second |            Time |
| ----------------------------- | -------------: | --------------: |
| **Plain code, one Mac**       |             87 |  **69 minutes** |
| Docling, one Colab L4 GPU     |     1.5 to 2.2 | **2 to 3 days** |
| Docling, the same Mac, no GPU |        about 1 |      **4 days** |

The two Docling times are estimates. The speeds were measured on other pages:

- **Colab L4:** 70,450 pages with tables took 7.5 hours, or 2.6 pages a second. Simple pages reached 8.1. Directory and drug list pages are dense and were the slowest, at 1.5 to 2.2, so that is the speed used here.
- **Mac:** 1,329 pages.

The GPU cuts the time by about a third to a half, and plain code is still about 40 to 60 times faster. Docling's text would also need our rules afterwards to turn it into providers.

## Passing the checks didn't mean correct

| What happened                                                            | How it was found                                                              |
| ------------------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| 99.9% of rows passed, but most web addresses had a stray space           | One bad address turned up in a review, and a count followed                   |
| The first full read passed at 99.95% with wrong counties and specialties | 60 pages were compared with their PDFs. 21 had a wrong field                  |
| A filter emptied 138 enrollment pages                                    | 40 random pages were compared. The checker used the same filter as the reader |
| Tuned search did worse than plain keyword search on new questions        | 7,800 new questions, half from states kept apart                              |

A check only measures what it looks at. Fixing 82,615 counties and 120,537 specialties moved the pass rate from 99.95% to 99.98%.

A person has checked 102 directory pages, and 100 were correct. That is a small part of 359,490.

## What carries over to 1M+ pages

- **Profile before choosing tools.** The mix of page types decides the cost, not the page count.
- **Use code where layouts repeat,** and pay for a strong model only where code fails.
- **Plant errors** to test every check, and make the checker independent of the reader.
- **Set the stopping rule before the experiment.**

At 87 pages a second, a million pages like these would take a little over 3 hours. That is arithmetic, not a test, and it only holds if the layouts repeat as much as they do here.

{% assign more = site.posts | where: "topic", "500k_pages" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
