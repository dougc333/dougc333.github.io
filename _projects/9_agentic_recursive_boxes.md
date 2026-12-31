---
layout: page
title: "Recursive Bounding Boxes: Validating Layout and Schema with LLMs"
description: "Page, block, cell: check the layout and the schema at each level, and repair only the part that failed."
importance: 7
category: agentic programming
---

Sent a whole page of dense boxes, a model mixes them up. Sent one block, it does well. So split the page into blocks, and the blocks into cells, and check each level before going deeper.

```text
page
└── block     layout: is the box on the printed lines?    schema: is it the right block?
    └── cell  layout: is there one value in it?           schema: does the value fit the field?
```

## What is checked at each level

The example is a bill of lading with 8 blocks and 79 fields.

| Level    | Layout check, in code                              | Schema check, in code                                                           |
| -------- | -------------------------------------------------- | ------------------------------------------------------------------------------- |
| Page     | Every block is found                               | The page fits the spec of its form                                              |
| Block    | Box edges are within 6 pixels of the printed lines | The expected labels are inside                                                  |
| Cell     | Text belongs to this cell only                     | The value fits its pattern, such as a container number with a valid check digit |
| Document |                                                    | Values agree with each other, such as one weight for each container             |

The line check is done before any model is called, so a wrong box fails at no cost.

## Repair only what failed

1. Read each cell.
2. Check it. If it fails, read **that cell** again, not the page.
3. Build the HTML from the cells with code. The model never writes the table itself.
4. Compare the picture of the HTML with the original.

**Text comes first.** The visual comparison starts only when every cell has passed, and a visual repair is rejected if it changes a word that was already checked.

## Where to stop

- **A limit at each level:** at most 5 passes for the text and 10 for the visual check.
- **Keep the best attempt.** A saved run on a chart went from 11 errors to 2 and back to 12.
- **Say when it isn't sure.** A cell that fails three times is marked uncertain, and the document goes to a person.

## What was measured

Read block by block, Claude Opus 5.5 and GPT-4o each got all 79 fields right on one page. I haven't yet run the same page in one piece with the same scoring, so there is no number for how much splitting helps.

[The code](https://github.com/dougc333/geha/tree/main/PDF_processing/bill_lading) · [Layout and schema]({% link _projects/9_agentic_schema_layout.md %}) · [Finding the boxes]({% link _projects/9_agentic_bounding_boxes.md %})

{% assign more = site.posts | where: "topic", "recursive_boxes" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
