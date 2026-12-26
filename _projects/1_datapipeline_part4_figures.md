---
layout: page
title: "Data Pipeline Part 4: LLM Figure Parsing"
description: Figures are histograms, line charts, pie charts, any figure which conveys information. The suprising find is figure can be converted to tables. 
img: assets/img/datapipeline/part4_cover.png
importance: 4
category: data pipelines
math: true
toc:
  sidebar: left
---




* Failed Unstructured Parse Cant parse histogram correctly





Figures are vector objects inside the PDF. Thay can be image only or vector drawings. Each corpus is different and has different examples of pdf content. Most Figures can be converted to HTML and extraccted. After extraction figures in this particular corpus can be converted to tables. 

The PDF histograms annotated with text cannot be parsed correctly using the online parsing services. Here is an example. 


A correct parse should yield a table. A histogram, a pie chart, gauge figures can all be converted to tables then loaded to a database for faster access when the corpus reaches 1m+ pages. 




