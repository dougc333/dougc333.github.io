---
layout: page
title: "Data Pipeline Part 3: Reproducible Ingestion of Text, Tables, and Figures"
description: Replacing fragile, non-reproducible LLM parsing calls with deterministic Python harnesses, layout+schema spec files, and bounded visual recovery loops across tables, dense forms, and charts
img: assets/img/datapipeline/part3_cover.png
importance: 3
category: data pipelines
math: true
toc:
  sidebar: left
---



LLM As judge coputer use: 




Replacing with harness and spec file: 

Adds coverage_policy_kit/judge/:

judge_harness.py: judges every page of every coverage-policy PDF, then approves or unapproves pages through the inspector API (the same endpoints the UI buttons call). Dry run by default; --apply changes approvals.
judge_spec.json: thresholds and per-page overrides, each with a reason.
How a page is judged: Docling and the extractor must agree on the table count, and for native pages the table cell text must match the PDF region words (recall and precision >= 0.97). Pages with no table in both tools pass as no_tables. Anything else is left unresolved unless the spec overrides it. A document with any rejected page is rejected; otherwise it is approved only if no page is unresolved.

Result on the current corpus: 258 pages, 35 documents, about 68 s. 34 documents approve, 1 rejects (infertility-services-20261231: empty or wrong tables on pages 22-30). --apply made 0 changes because the approvals already matched.


Rejected: 



Seven pages were rejected, all in geha-coverage-policy-infertility-services-20261231. That is the only rejected document, and it has 50 pages.

Page	Verdict	Why
22, 24, 27, 28, 29	rejected	The extracted table has a header row and 0 data rows
26, 30	rejected	The table shows rows from other pages
1, 31	unresolved	Docling sees a table the extractor missed











**Source Repository:** [github.com/dougc333/geha](https://github.com/dougc333/geha/document_ingestion_workflow) (`document_ingestion_workflow/`, `crawl_dir/`, `coverage_policy_kit/`)

---

## Deterministic Harnesses + Spec Files Beat Repeated LLM Calls

A LLM call is **not reproducible**. Even at `temperature = 0`, a model call that works today can drift when weights are updated at the source without user notifications, model changes because of security, Presedential Orders, cost, or prompts interact differently with an edge-case layout. 

Commercial parsing APIs (Unstructured, LlamaParse) still produce errors. such as 
1) silent column shifts on dense forms, inability to deal with blank values in row positions 
2) replacing column headers with pandas integers in cross-page table boundaries 
3) and fail to convert Ernst and Young pdf histogram figures annotated with text to parsed figures. All commercial sw fails on these coimplex graphics rich cases where there is text annotations. A LLM call to create a HTML looped limit 3times to prevent cost explosion fixes this. Extracting from a visually equivalent HTML page fixes all parsing errors and is reproducible and archivable. Adding a spec file and python code removes the dependence on LLMs.  

**The real cost of a document pipeline is the 1-year backfill cost, not a single run.** Re-running a multi-pass Vision LLM loop across hundreds of PDFs every time you change chunking or metadata explodes both cost and variance:



$$
C_{\text{year, VLM loop}} = N_{\text{backfills}} \cdot N_{\text{pages}} \cdot \bar{k}_{\text{passes}} \cdot c_{\text{VLM}}
\qquad \text{vs.} \qquad
C_{\text{year, compiled specs}} = C_{\text{compile once}} + N_{\text{backfills}} \cdot \$0
$$

The demo architectures in `document_ingestion_workflow/` solves this by treating extraction as **deterministic orchestration with bounded recovery**, not an unconstrained agent:

1. **Route deterministically (`LayoutToolRouter`)** to the cheapest exact tool per document profile (`native PDF text`, `authored figure specs`, `named-cell form schema`, or `bounded visual HTML loop`).
2. **Define both Layout and Schema before any LLM call** so the model operates inside a strict structural contract rather than guessing page geometry.
3. **Verify against immutable source evidence** (PyMuPDF text layer, OpenCV ruling lines, Playwright pixel diffs) and **compile verified outputs into SHA-256-pinned spec files** so every future backfill runs in Python at `$0`.

```text
curated PDF (crawl_dir/raw/)
    │
    ▼
LayoutToolRouter (deterministic Python router in backend.py)
    ├──► Native text + tables (PyMuPDF / Docling, $0) -----------------------+
    ├──► Authored figure specs -> native-text verification ($0) -------------+
    ├──► Chart crops -> semantic HTML -> bounded Playwright visual loop -----+
    └──► Bill of Lading 8-block schema -> named-cell OCR + OpenCV check -----+
                                                                             ▼
                       source PDF (PyMuPDF PNG) ◄──► candidate HTML (Playwright PNG)
                                                                             │
                                                                             ▼
                       crawl_dir/runs/<family>/<doc>/<run>/ + qc-report.json (no auto-promote)
```

---

## Layout vs. Schema Across the Four PDF Content Types

Most PDF bytes are plain text, where PyMuPDF and Docling (`do_ocr=False`) already work deterministically. Errors concentrate in **tables, forms, and figures**—and each of the three has a different **Layout** and **Schema**:

| Category | Layout Context (Geometry) | Schema Contract (Semantics) | Primary Harness (`$0` / Deterministic) | Bounded Recovery When Parsing Fails |
|---|---|---|---|---|
| **Text** | Reading-order blocks, font sizes, margins, running footers (`FOOTER_ZONE = 60pt`) | Headings (`h1`–`h3`), paragraphs, nested lists, preserved `<a href>` links | PyMuPDF + Docling `HybridChunker` (`380`-tok body / `≤512`-tok cap) | Fallback to whole-page VLM only when `char_count < 150` or outlined fonts detected |
| **Tables** | Normalized `0..1000` `table_bbox` + padded `zoom_crop_bbox` + `col_x_bounds` | `section`, `headers[]`, `num_cols`, `num_data_rows`, `source_pages[]`, `continuation_of`, `excluded` (`revision_history`) | PyMuPDF `find_tables()` + stacked-header repair + page-break continuation merger (`coverage_tables/harness.py`) | 1-time 2-pass Vision LLM (`150 DPI` full page → `300 DPI` zoomed table crop) pinned to `specs/ocr_pages/` |
| **Forms** | Versioned multi-block geometry (`source_canvas`, named cell boxes, OpenCV printed ruling lines) | Named field dictionary (`SHIPPER`, `CONSIGNEE`, `BOOKING REF.`, 5 cargo columns, `TOTAL PACKAGES`) | `bill_of_lading_geometry.py` (`±6 px` OpenCV rule check) + deterministic HTML assembly (`harness_form`) | Re-OCR **only** the specific named cell flagged by segment text review (`≤ 6` iterations) |
| **Figures & Charts** | Page-scoped figure bounding box (`page-NNN.json`) keeping title, legend, axes, and footnotes intact | Chart type (bar, stacked bar, pie, histogram), series labels, category keys, exact printed `%`/values, **adjacent data table** | `figure_specs.py` checking every printed value against native PDF text inside the box (`$0`, `10×` faster) | `chart_figure_crop_html_correction` with immutable `native-evidence.json` + `A→B→A` cycle stop |

---

## 1. Table Ingestion: Native Harnesses vs. 1-Time OCR Compilation

