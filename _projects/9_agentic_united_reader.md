---
layout: page
title: "United Reader Error: 100% on Known Forms, 59% on New Ones"
description: "A form reader looked finished. Then it met three forms it had never seen, one of them from UnitedHealthcare."
img: assets/img/agentic/united-reader-missed.png
importance: 22
category: agentic programming
---

The reader takes a filled form and returns the answers as data. After 14 rounds of improvement it read **4,372 of 4,372** answers correctly. Then I gave it three forms it had never seen: a UnitedHealthcare form for doulas in Michigan, a New York proxy and a Treasury payment form.

It got 306 of 588 right. As an F1 score, that is **59%**.

{% include figure.liquid path="assets/img/agentic/united-reader-missed.png" title="The Michigan doula form with a field the reader missed 10 times" class="img-fluid rounded z-depth-1" zoomable=true %}

<div class="caption">The review page for the Michigan doula form. "Look here: the reader missed it 10 times."</div>

## The error

| The reader's first design | On forms it practiced on | On three new forms |
| ------------------------- | -----------------------: | -----------------: |
| Answers on the forms      |                    4,372 |                588 |
| Read correctly            |                **4,372** |            **306** |
| Wrong text                |                        0 |                138 |
| Missed                    |                        0 |                144 |
| Invented in an empty box  |                        0 |                  2 |

The first column says the reader is done. The second says it had learned these forms, and not how to read a form.

## Why it happened

The reader **guessed the layout from the labels**. It looked for "Address:" and took the text to the right of it, or below it. Each round added a rule for something that went wrong:

- A label may end in a colon or in underscores.
- Look for a label only inside its own section.
- Round buttons count as boxes to tick, but not inside a square.

Every rule was right for the forms at hand. Together they described those forms. On the doula form the answers sit on lines, a question runs over two lines, and the roster is a table.

## The fix: don't guess what you can know

The sender fills in **our** blank form. So the place of every answer is known before anyone writes on it. The blank PDF even has a box for each field:

```json
{
  "name": "payment.same_address",
  "label": "Is the above address used for payment and correspondence?",
  "type": "choice",
  "options": ["Yes", "No"]
}
```

A person approves this schema once for each form, on the page in the picture. The doula form has 42 fields. After that the reader has two easy questions left: what is written in this box, and was it there on the blank form?

I threw the old rules away and started again. Each idea was tested alone:

| Idea                                                    | F1, practice |
| ------------------------------------------------------- | -----------: |
| Take the words in the middle of each approved box       |        86.5% |
| What is printed on the blank form is never an answer    |        88.1% |
| A box is ticked if it got darker than on the blank form |        96.8% |
| A line of text belongs to the box where it starts       |        98.9% |
| The next line of the same answer belongs to it too      |        99.4% |
| Some fonts store the hyphen as another character        |        99.9% |

On test copies with new people and fonts, it read **7,882 of 7,884** typed answers correctly.

## Don't compare 59% with 99.9%

They answer different questions. 59% is for forms nobody had prepared. 99.9% needs an approved schema first, and it was measured on new **copies** of 13 forms that have one. A form without a schema is not read at all now. For a company that knows its own forms, that is the better deal.

## What it still can't do

- **Handwriting:** 68.3%. That is also what the OCR model reads on clean white paper, so more rules won't help. A better OCR model would.
- **Real forms:** every copy was filled in by code, with invented people. Real ones have stamps, crossed-out answers and photos taken at an angle.

## What to take from it

1. **Keep some forms locked away** from the start. Without those three, I would have stopped at 100%.
2. **A long list of rules is a warning.** Each one fixed a form, and none of them taught the reader about the next one.
3. **Ask what you already know.** The blank form was there the whole time.

[How test sets wear out]({% link _projects/9_agentic_dev_test_sets.md %}) · [Specifying layout and schema]({% link _projects/9_agentic_pdf_specs.md %})

{% assign more = site.posts | where: "topic", "united_reader" %}
{% if more.size > 0 %}

## More on this topic

{% for post in more %}

- [{{ post.title }}]({{ post.url | relative_url }})
  {% endfor %}
  {% endif %}
