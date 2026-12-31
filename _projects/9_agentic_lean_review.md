---
layout: page
title: "How to Visualize and Review the Lean States of Your Policy Document"
description: "5,987 states on one screen, grouped under 25 rules, each next to the highlighted words of the brochure."
importance: 16
category: agentic programming
---

Lean can prove that a checker follows the rules as written. It can't tell you whether the rules were **copied right from the document**. A person has to check that, and nobody will read 5,987 cases.

**[Open the review page]({{ '/assets/html/lean-rule-review.html' | relative_url }}#rules)** · [How the rules were written in Lean]({% link _projects/9_agentic_lean_guardrails.md %})

## What a state is

A state is one full set of facts about a person. For family members in a dental plan:

| Fact                        |    Values |
| --------------------------- | --------: |
| Kind of member              |         2 |
| Relation, such as stepchild |         6 |
| Age, 0 to 30                |        31 |
| Married                     |         2 |
| Full-time student           |         2 |
| Can't support themselves    |         2 |
| Lives with the member       |         2 |
| **All combinations**        | **5,952** |

The 35 states of the members themselves bring it to 5,987. Lean prints every one with its answer.

## See them all at once

{% include figure.liquid path="assets/img/agentic/lean-review-map.png" title="All 5,987 states, one square each" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">One square is one state, and the color is the answer. Click a square to open its rule.</div>

The squares are sorted by rule, so each rule is a solid band. The yellow bands are states the brochure doesn't settle. There are 605 of them, and the agent refers those people to GEHA.

## Review the rules, not the states

{% include figure.liquid path="assets/img/agentic/lean-review-rule.png" title="A rule next to the highlighted words of the brochure" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The rule in plain words, the brochure's own words, and the states that follow from it.</div>

All 5,987 states come from **25 rules**. For each rule the page shows the brochure with the exact words highlighted, and asks one question: do they agree? One answer can cover hundreds of states. This rule covers 528.

## Then test yourself

{% include figure.liquid path="assets/img/agentic/lean-review-blind.png" title="The blind test" class="img-fluid rounded z-depth-1" zoomable=true %}

When you see the answer first, it is easy to agree with it. The [blind test]({{ '/assets/html/lean-rule-review.html' | relative_url }}#blind) hides it for 60 states: at least one from every rule, extra ones at ages 20 to 23 where the rules change, and random ones. Where you differ, either you or the table is wrong, and both are worth knowing.

## How to build one for your document

1. **List the facts** that change an answer, and the values each can have.
2. **Let Lean print every combination** with its answer, one per line.
3. **Group the states by rule in a second program,** written separately. Here the build stops if it ever disagrees with Lean about a family member.
4. **Store the quote behind each rule,** find it on the PDF page, and save the boxes to highlight.
5. **Put it in one HTML file:** the map, the rules with their quotes, and the blind test.

## What it doesn't catch

- **A fact that was left out.** If the document depends on something that isn't in the list, no square shows it. Read the source pages once from start to end.
- **A document that changed.** The highlights belong to the 2027 brochure. A new edition needs a new build and a new review.

It is a tool for reviewing rules, and not advice about anyone's coverage.

{% assign more = site.posts | where: "topic", "lean_review" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
