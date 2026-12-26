---
layout: page
title: "Data Pipeline Part 4: LLM Form Parsing"
description: Parsing of Forms using LLM requests/responses.
img: assets/img/datapipeline/part4_cover.png
importance: 4
category: data pipelines
math: true
toc:
  sidebar: left
---
* Written by a human. 

# Form processing

* Forms by definition have both a layout and schema. The layout defines the placement of the header and footer, the rows and columns in the body. The schema defines the purpose of each box. Common schemas include name, addresss, insurance policy number, etc.. 

* We use a bill of lading as a substitute for the general class of FORMS.  

* always send a layout and schema with a FORM prompt. The LLM will return a layout and values for the schema. We show how to correct errors in parsing APIs and how to achieve 100% accuracy using prompts and LLM as a judge. This allows high form processing throughput without a human having to promote every form. 

* Use a prompt to describe the layout and schema

```text


```

* 



# Failed Unstructured Parse Cant detect multiple rows

{% include figure.liquid path="assets/img/datapipeline/ey_bounding_argon.png" title="ey bounding box" class="img-fluid rounded z-depth-1 w-70 mx-auto d-block" %}




Filled forms are confidential with PII. It may be the case a FORM cannot be sent over the internet to a commercial model and any LLM call has to be open weight model locally served behind a firewall. 












