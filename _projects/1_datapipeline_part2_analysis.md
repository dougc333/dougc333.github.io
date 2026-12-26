---
layout: page
title: "Data Pipeline Part 2: Pre-Ingestion Analysis & Deduplication"
description: Pareto concentration, 5-tier whole-file duplicate detection, shingling/MinHash, download provenance, and LPT workflow scheduling
img: assets/img/datapipeline/graphs.png
importance: 2
category: data pipelines
math: true
toc:
  sidebar: left
---

Starting the crawl_dir stats server. This is no longer a repo from a single website but multiple sources combined together. 

```bash
cd /Users/dc/geha && PYTHONPATH=/Users/dc/geha .venv/bin/python -m crawl_dir.src.stats_server
```

There is no typescript server. React FE w/fastapi. 

Building React dist
```bash
cd /Users/dc/geha/crawl_dir/stats_app && npm install && npm run build
```

# Stats Server


**Source Repository:** [github.com/dougc333/geha](https://github.com/dougc333/geha) (`crawl_dir/analytics/ui`)

---



