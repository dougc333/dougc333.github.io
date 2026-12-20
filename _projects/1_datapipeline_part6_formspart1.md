---
layout: page
title: "Data Pipeline Part 4: Verification, Audit Trails & RAG Indexing"
description: Deterministic QC gates, security/PII governance, signed promotion manifests, and read-only delivery to downstream RAG & MCP apps
img: assets/img/datapipeline/part4_cover.png
importance: 4
category: data pipelines
math: true
toc:
  sidebar: left
---
* Form processing

# Written by a human. 

Filled forms are confidential with PII. It may be the case a FORM cannot be sent over the internet to a commercial model and any LLM call has to be open weight model locally served behind a firewall. 

We use a bill of lading as a substitute for the general class of FORMS.  We create an image only FORM with a generic template and variants around the generic template with varying columns and rows. We show through generalization we can achieve xx% accuracy using a python harness paired with a SPEC file. 


Forms by definition have both a layout and schema. The layout defines the placement of the header and footer, the rows and columns in the body. The schema defines the purpose of each box. Common schemas include name, addresss, insurance policy number, etc.. 

The purpose of this is to explain a general purpose framework for processing all forms. As a motivating example we show unstructured has an error in parsing the following bill of lading form, unable to distinguish the number of rows in a row block. 

Some assumptions: 
1) always send a layout and schema with a FORM prompt. The LLM will return a layout and values for the schema. We show how to correct errors in parsing APIs and how to achieve 100% accuracy using prompts and LLM as a judge. This allows high form processing throughput without a human having to promote every form. 





**Source Repository:** [github.com/dougc333/geha](https://github.com/dougc333/geha) (`crawl_dir/`)

