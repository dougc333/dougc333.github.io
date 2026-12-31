---
layout: page
title: "Automating Bounding Box Detection with LLMs"
description: "Three ways to get boxes around tables and figures without drawing them by hand, and a check that needs no model."
img: assets/img/datapipeline/ey_bounding_argon.png
importance: 6
category: agentic programming
---

A box around the right table or figure is the first step of extraction. If it is wrong, everything after it is wrong too. Drawing boxes by hand doesn't scale, so the question is who proposes them and who checks them.

{% include figure.liquid path="assets/img/datapipeline/ey_bounding_argon.png" title="Boxes proposed for a figure" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">Boxes that a model proposed for one figure, over several attempts.</div>

## Three ways to propose a box

| Who proposes             | How                                                                          | Good for                    |
| ------------------------ | ---------------------------------------------------------------------------- | --------------------------- |
| A layout model (Docling) | Finds tables on every page, no LLM                                           | Tables in reports           |
| A vision model           | Looks at the page image and returns coordinates as JSON                      | Figures and charts          |
| A model with a mouse     | Claude sees the page in a browser, draws a box, looks again, and corrects it | Any PDF, one page at a time |

All of them save the same format, with coordinates from 0 to 1000 so they don't depend on the image size.

## Check the box without a model

A PDF knows where its own words are. So code can list the words inside the box and compare them with what the model says is there:

- A title that the model reports but isn't inside the box means the box is too small or in the wrong place.
- A percentage that isn't printed inside the box means the model made it up, or read it from another figure.

The errors go back to the model as text, such as "words not printed inside the figure box: plan, offer, years", and it proposes a new box.

## More attempts don't always help

One saved run on a chart had 11 errors at first, then 2, then 12. The model moved the box to the right place and away again. A second run on the same page was right the first time.

So keep the best attempt, not the last one, and stop after a fixed number. [More on checking at every level]({% link _projects/9_agentic_recursive_boxes.md %}).

Boxes from a model stay proposals until they pass the check or a person approves them. A scanned page has no words to compare, so it always goes to a person.

[The code](https://github.com/dougc333/geha/tree/main/bounding_box)

{% assign more = site.posts | where: "topic", "bounding_boxes" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
