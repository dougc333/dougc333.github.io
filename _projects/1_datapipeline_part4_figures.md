---
layout: page
title: "Data Pipeline Part 4: Form Spec compiler
description: Forms come in groups. Deterministic code for form box layout coordinates, run python guardrails to establish bounds and extract after compiler charcterized and layout verified. 
img: assets/img/datapipeline/part4_cover.png
importance: 4
category: data pipelines
math: true
toc:
  sidebar: left
---

Figures are vector objects inside the PDF. Thay can be image only or vector drawings. Each corpus is different and has different examples of pdf content. Most Figures can be converted to HTML and extraccted. After extraction figures in this particular corpus can be converted to tables. 

The PDF histograms annotated with text cannot be parsed correctly using the online parsing services. Here is an example. 


A correct parse should yield a table. A histogram, a pie chart, gauge figures can all be converted to tables then loaded to a database for faster access when the corpus reaches 1m+ pages. 



**Source Repository:** [github.com/dougc333/geha](https://github.com/dougc333/geha/document_ingestion_workflow) (`document_ingestion_workflow/`)

