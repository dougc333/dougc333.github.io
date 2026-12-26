---
layout: page
title: "Data Pipeline Table Ingestion Part 3: LLM Table parsing and spec files"
description: A PDF image sent to a LLM for table extraction requires a layout context and schema context to reduce hallucination. Replace LLM calls with python harness code and spec files for reproducibility. 
img: assets/img/datapipeline/part3_cover.png
importance: 3
category: data pipelines
math: true
toc:
  sidebar: left
---


# Table Pipelines
There are 2 types of table pipelines
# scanned-page-html-correction pipeline 
the LLM reads the source PDF and produces candidate/tables/table-001.json (headers + rows) and table-001.html (rendered).
# pymupdf pipeline

Table extraction can be handled without a LLM call for simple PDFs. If the pdf has embedded text in it, the table borders can be inferred using 


* Garbled Revision Date

10/10 page.md (garbled — from the cached LLM extraction, chunk-0002 in chunks.old.jsonl):

```text
Original Effective Date:

12/5/2022

12/5/2022; 11/7/2023; 4/25/2024; 9/24/2024; 11/4/2024; 10/1/2025

Revision Date(s):

10/1/2025

Review Date:
```


{% include figure.liquid loading="eager" path="assets/img/datapipeline/date_errors.png" title="Example image" class="img-fluid rounded z-depth-1" zoomable=true %}



The 10/10 run used a stale cached LLM extraction (split_cache_hit: true). That cached extraction had already mis-assigned the revision dates to the wrong label. 

The final.html is a correct render of page.md in both cases 

The renderer itself
The final.html is Docling's HTML output. The bendamustine runs don't ship their own renderer script — the Docling HTML Serializer does the conversion. (A different coverage-policies run — aa_source_not_consistent--geha-coverage-policy-infertility-services — uses per-page renderers/page_001.py → spec_runtime.py, a deterministic spec-to-HTML renderer with its own document-style.json, but that's a separate pipeline with different CSS, not the Docling style used here.)

11/20 page.md (correct — from native_pdf_text_structure):

The 11/20 run did a fresh deterministic extraction with native_pdf_text_structure (a PyMuPDF-based structural text extractor), which correctly preserved the label/value pairing from the PDF.

```text
Original Effective Date: 12/5/2022

Revision Date(s): 12/5/2022; 11/7/2023; 4/25/2024; 9/24/2024; 11/4/2024; 10/1/2025

Review Date: 10/1/2025
```

{% include figure.liquid loading="eager" path="assets/img/datapipeline/date_correct.png" title="Example image" class="img-fluid rounded z-depth-1" zoomable=true %}


* Table Header Error
Some software packages turn a multipage pdf into single page pdfs causing tables to cross page boundaries. This has the effect of a headerless table and the software will insert integers for column names: 


{% include figure.liquid loading="eager" path="assets/img/datapipeline/part2_datapipeline_header_error.png" title="Example image" class="img-fluid rounded z-depth-1" zoomable=true %}

To fix this: 





* Harness and spec file: 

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
