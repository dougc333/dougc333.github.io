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

## Reinforcement learning

- [CS224R notes](https://github.com/dougc333/cs224r#readme): imitation learning, MuJoCo MPC, DQN, offline and goal-conditioned RL, with videos of the trained agents.

## Course work

- [CS230: Duplicate Question Detection]({% link _projects/7_cs230.md %}): the deep learning course project, with Shiyuan Gu. The best network reached 83.4% test accuracy on Quora question pairs.
- [CS142: Web Applications](https://github.com/dougc333/cs142): CSS layout, JavaScript, and a date picker without a framework.

See [all projects]({{ '/projects/' | relative_url }}) or the [code]({{ '/repositories/' | relative_url }}).
