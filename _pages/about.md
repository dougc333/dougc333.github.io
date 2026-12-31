---
layout: about
title: about
permalink: /
subtitle: Document data pipelines, agent harnesses and reinforcement learning

selected_papers: false
social: true # links from _data/socials.yml

announcements:
  enabled: false

latest_posts:
  enabled: false
---

Projects on turning large PDF collections into data that can be searched and checked, on running language models as agents, and on reinforcement learning. The write-ups show how each part works and what was measured.

## Live demos

Read-only demos built from public GEHA health plan documents. They are not GEHA websites. [All four on one page](https://dougc333.github.io/geha/).

- [Corpus](https://dougc333.github.io/geha/corpus/): every stage from PDF to searchable text, with each page beside its extracted text. Not all of it has been approved, and the site says which parts.
- [Document ingestion](https://dougc333.github.io/geha/document-ingestion/): replays saved runs that turn PDFs into checked text and tables.
- [Enrollment agent](https://dougc333.github.io/geha/enrollment-agent/): plays recorded chats about dental plan enrollment.
- [Eligibility simulator](https://dougc333.github.io/geha/simulator/): checks who can enroll against rules written in Lean.

## Agentic programming

- [Prompt guardrails to prevent hallucination]({% link _projects/9_agentic_prompt_guardrails.md %})
- [Hard guardrails and Lean for policy documents]({% link _projects/9_agentic_lean_guardrails.md %})
- [OCR forms schema error: example in BOL with PaddlePaddle OCR]({% link _projects/9_agentic_ocr_schema_error.md %})
- [Schema and layout in document understanding]({% link _projects/9_agentic_schema_layout.md %})
- [Case study: ingesting 500k pages as a proxy for 1M+]({% link _projects/9_agentic_500k_pages.md %})
- [Policy documents as state machines, not chunks]({% link _projects/9_agentic_policy_state_machines.md %})
- [Automating bounding box detection with LLMs]({% link _projects/9_agentic_bounding_boxes.md %})
- [Recursive bounding boxes: validating layout and schema]({% link _projects/9_agentic_recursive_boxes.md %})
- [Fine-tuning embeddings and rerankers: is it worth it?]({% link _projects/9_agentic_finetuning_retrieval.md %})
- [The three RAG pipeline errors]({% link _projects/9_agentic_rag_errors.md %})
- [Multi-hop email search vs beam search and MCTS]({% link _projects/9_agentic_multihop_search.md %})
- [Ingesting Word, Excel and PowerPoint files]({% link _projects/9_agentic_office_formats.md %})
- [Case study: Dealroom, a hard benchmark and a poor tuning target]({% link _projects/9_agentic_dealroom_benchmark.md %})
- [Generating dev and test sets with an LLM]({% link _projects/9_agentic_dev_test_sets.md %})
- [Replacing LLM calls with deterministic code]({% link _projects/9_agentic_deterministic_code.md %})
- [Why and how to build your own harness]({% link _projects/9_agentic_own_harness.md %})
- [How to visualize and review the Lean states of your policy document]({% link _projects/9_agentic_lean_review.md %})
- [How to specify layout and schema for PDF pages with embedded text and tables, without LLMs]({% link _projects/9_agentic_pdf_specs.md %})
- [Table parsing errors when tables cross page boundaries]({% link _projects/9_agentic_page_breaks.md %})
- [GEHA case study: ingestion pipeline]({% link _projects/9_agentic_geha_pipeline.md %})
- [Deep dive into GEHA policy extraction]({% link _projects/9_agentic_policy_extraction.md %})
- [Fixing Unstructured parsing errors]({% link _projects/9_agentic_unstructured_errors.md %})
- [Unstructured parsing error in a chart, fixed by specifying the layout]({% link _projects/9_agentic_chart_layout.md %})
- [BOL block layout, schema extraction and LLM as judge: 100% on each cell]({% link _projects/9_agentic_bol_judge.md %})
- [United reader error: 100% on known forms, 59% on new ones]({% link _projects/9_agentic_united_reader.md %})
- [LLM PDF to HTML conversion]({% link _projects/9_agentic_pdf_to_html.md %})
- [Self-improving agents: from -11 to 11 without training the model]({% link _projects/9_agentic_self_improving.md %})
- [Bounding boxes, automatic and manual: from a box to an approved table]({% link _projects/9_agentic_box_to_table.md %})

## Data pipelines

A series on turning health plan documents into reliable data, from raw files to search:

- [Directory structure and promotion gates]({% link _projects/1_datapipeline_part1_dirstructure.md %})
- [Pre-ingestion analysis and deduplication]({% link _projects/1_datapipeline_part2_analysis.md %})
- [Tables: LLM parsing and spec files]({% link _projects/1_datapipeline_part3_tables.md %})
- [Figures]({% link _projects/1_datapipeline_part4_figures.md %})
- [Verification, audit trails and RAG indexing]({% link _projects/1_datapipeline_part6_formspart2.md %})
- [Word, PowerPoint and Excel files]({% link _projects/1_datapipeline_part7_doc_pptx_xlsx.md %})
- [PDF routing: code first, OCR only where needed]({% link _projects/5_pdf_routing.md %})

## Agent harnesses

- [BrowserGym × DeepSeek]({% link _projects/4_BrowserGym.md %}): a language model drives a real Chromium browser through the MiniWoB++ tasks. It solved 29 of 37 recorded episodes, and the write-up explains the failures.
- [Why agents invent filenames]({% link _projects/5_agent_hallucinations.md %}): an agent reported a file that never existed. The run is replayed from the same context with Qwen3-32B and DeepSeek V4 Flash.

## Reinforcement learning

- [CS224R notes](https://github.com/dougc333/cs224r#readme): imitation learning, MuJoCo MPC, DQN, offline and goal-conditioned RL, with videos of the trained agents.

## Deep Learning

- [CS230: Duplicate Question Detection]({% link _projects/7_cs230.md %}): the deep learning course project, with Shiyuan Gu. The best network reached 83.4% test accuracy on Quora question pairs.

## React/TS

- [CS142: Web Applications](https://github.com/dougc333/cs142): CSS layout, JavaScript, and a date picker without a framework.

See [all projects]({{ '/projects/' | relative_url }}) or the [code]({{ '/repositories/' | relative_url }}).
