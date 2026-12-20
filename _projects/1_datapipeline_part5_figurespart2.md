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

**Source Repository:** [github.com/dougc333/geha](https://github.com/dougc333/geha) (`document_ingestion_workflow/`, `crawl_dir/`, `coverage_policy_kit/`)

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

Across the 35 curated GEHA coverage-policy PDFs (258 pages), PyMuPDF preflight immediately separates the corpus into two tracks:

- **33 PDFs (251 pages = 97.3%):** Clean native extractable text (e.g., *Bendamustine*). Handled at **`$0`** by deterministic table extraction:
  - Stacked multi-line headers (`"Requires"` + `"Prior Auth"`) are folded into canonical column keys.
  - Broken ligatures (`"oi n"` → `"ion"`) are repaired deterministically.
  - Multi-page tables spanning a page break are consolidated into a single logical table with `source_pages: [6, 7, 8]` rather than fragmented into headerless orphan tables.
  - Page furniture such as `("Date", "Updates")` revision-history tables is explicitly tagged `excluded: revision_history`.
- **2 PDFs (7 pages = 2.7% — *Datroway* p1–4, *Elrexfio* p1–3):** Zero extractable characters on p1–3 (*Datroway*) and p1–2 (*Elrexfio*) because fonts were exported as **1,493–2,436 vector drawings**, plus full-page raster images on the final pages.

### Eliminating Repeated Visual Loops on the 7 OCR Pages
Running a 6-pass Playwright HTML-to-PDF visual correction loop on every backfill is slow and non-reproducible. Instead, `coverage_policy_kit/` compiles those 7 pages **once**:

1. **Pass 1 (150 DPI full page):** Fits inside Vision LLM longest-edge limits (`≤ 1568 px`) without silent downscaling; extracts structured blocks + rough normalized `[0..1000]` table bounding boxes using the known GEHA policy column schemas (`Preference | Requires Prior Auth | Drug Name | HCPCS Code | Description` and `Drug Name | HCPCS Code | Description`).
2. **Pass 2 (300 DPI zoomed, padded table crop):** Clips `zoom_crop_bbox` in PDF points first, renders at **300 DPI**, and verifies every cell, dosage, and HCPCS code (`^[A-Z]\d{4}$`) against the schema (`num_cols`, `num_data_rows`, `headers`).
3. **SHA-256 Spec Pinning:** Saves `specs/ocr_pages/<doc_id>/page-NNN.json` bound to `source_sha256`. Every subsequent backfill replays all **35 PDFs / 258 pages** through one shared HTML/Markdown renderer at **`$0`, 0 LLM calls, and 0 errors**.

---

## 2. Form Ingestion: Geometry Verification & Named-Cell OCR

Dense boxed forms (such as shipping **Bills of Lading** and multi-field insurance enrollment forms) break generic OCR and commercial table APIs because adjacent boxes share thin ruling lines and empty cells cause columns to collapse leftward.

`document_ingestion_workflow/bill_of_lading_workflow.py` solves this with a specialist **schema + geometry** route:

1. **Versioned 8-Block & 21 Named-Cell Contract:** Scales a canonical 8-block layout (`header`, `form`, `table`, `footer`) and 21 named cells (`SHIPPER`, `CONSIGNEE`, `NOTIFY PARTY`, `BOOKING REF.`, `OCEAN VESSEL / VOYAGE`, 5 cargo columns, `TOTAL NUMBER OF PACKAGES`, `SIGNED FOR THE CARRIER`) from its `2136 × 3584` source canvas.
2. **`$0` OpenCV Ruling-Line Verification (`bill_of_lading_geometry.py`):** Before spending a single OCR token, morphological horizontal/vertical opening (`MIN_LINE_PX = 60`, `COVERAGE = 0.5`) extracts the actual printed ruling lines on the page and checks every block and cell edge within a `±6 px` tolerance (`ok | off | no_line`). Any misaligned box fails fast before OCR runs.
3. **Named-Cell OCR + Deterministic HTML Assembly:** Each cropped named cell is OCR'd individually into structured JSON (`structured-ocr.json`), and Python assembles the HTML template deterministically—no LLM invents HTML table markup.
4. **Surgical Re-OCR & Text-Only Visual Diff (`ignored_css_errors`):**
   - Each segment is rendered via `render_html_with_playwright` and compared against the PyMuPDF source crop for up to **6 iterations**.
   - If an error is found, the loop **re-OCRs only the specific named cell implicated by the error** instead of regenerating the entire page.
   - **Critical prompt/filter rule:** Visual review checks **literal text fidelity only** (missing, wrong, duplicated, extra, or reordered text). CSS, font substitution (missing fonts on macOS), border thickness, spacing, and wrapping differences are stripped by a deterministic post-filter into `ignored_css_errors` so styling noise never causes false mismatches.
5. **Deterministic Structural Field Check (`bill_of_lading_verification.json`):** Validates all 5 cargo headers, checks parsed values against their source OCR column and output HTML/Markdown, verifies package totals and template anchors, and flags malformed characters.

---

## 3. Figure & Chart Ingestion: Converting Charts Into Retrievable Tables

Standard PDF extractors and commercial parsing APIs dump chart text as a bag of disconnected axis numbers and legend words—**none convert histograms, bar charts, and pie charts into clean, retrievable data tables**.

In `document_ingestion_workflow/` + `crawl_dir/src/pipeline/figure_specs.py`, figures are always **page-scoped** (a visual region cannot cross a page boundary) and handled via two routes:

### Route A: Authored Figure Specs (`$0`, Deterministic — Preferred for Backfills)
For chart-heavy reports like the **29-page 2025 EY/LIMRA Workforce Benefits Study**, each figure page has a versioned JSON spec (`bounding_box/annotations/research/.../figure-specs/page-NNN.json`) recording the figure's bounding box, labels, categories, series colors, and values:

1. Loads the page spec and extracts the **native PDF text strictly inside the figure's bounding box** via PyMuPDF.
2. Verifies **every printed percentage, number, and label** in the spec against the immutable PDF text layer.
3. Deterministically renders accessible semantic HTML (SVG/bar/pie visual) **plus an adjacent `<table class="data">`** so downstream BM25/vector search retrieves exact chart values.

### Route B: Bounded Visual Crop Recovery (`chart_figure_crop_html_correction`)
When a figure report has no authored specs yet (e.g., the **2025 KFF Employer Health Benefits Survey**):

1. Detects figure/chart bounding boxes on the page, saving `segments/figures-overlay.png`, `segments/regions.json`, and individual crop PNGs.
2. Maps each crop box back to the single-page `source.pdf` and extracts embedded words/coordinates into **`native-evidence.json`**—passed as immutable grounding evidence so the vision model cannot hallucinate a percentage, sign, or year.
3. Runs a bounded **Playwright render → visual review → correction** loop (`≤ 6` iterations per figure), with **candidate SHA-256 hash tracking** to stop `A → B → A` oscillation immediately and retain the lowest-error candidate on failure.
4. Drafts `page.spec.json` (`status: needs_review`) via `scan_app/` so human-verified charts can be promoted into Route A specs for `$0` future backfills.

### Measured Benchmark: 29-Page EY/LIMRA Report (MacBook Wall Time)

| Ingestion Approach | Model Calls | Wall Time | Verification Method | Outcome |
|---|---:|---:|---|---|
| Whole-page semantic HTML (`gpt-4.1-mini` generate/review/correct) | Every visual page (≤ 6 passes) | 521–803 s *(14 pages)* | Model reviewer only | 2 of 3 runs failed QC (2 and 11 errors left) |
| Chart/figure crop loop (`figure_segmentation`, `gpt-4.1-mini`) | Every figure (≤ 6 passes) | 878 s *(stopped at 16/29 pages)* | Model reviewer; 3/16 figures failed | Never finished; invented labels on Figure 2 |
| **Authored figure specs (`figure_specs.py`, no model)** | **0** | **56–68 s *(all 29 pages)*** | **Every printed value & label checked against native PDF text** | **26 figures, 0 verifier errors, 20/20 pages passed (~10× faster, `$0`)** |

---

## 4. Recovery Loop Controls & Durable Orchestration

When a route does invoke a Vision LLM (a bounded ReAct-style generate → render → compare → correct loop), deterministic middleware keeps the loop safe, auditable, and bounded:

- **Exact Renderer Separation (`ScreenshotToolRouter`):** `render_pdf_page_with_pymupdf` (`50–300 ms`, `$0`) renders authoritative page-only pixels without browser chrome, while `render_html_with_playwright` renders candidate HTML. The LLM can **never** skip browser rendering (`html_render_started` / `html_rendered` trace events are mandatory).
- **External-Resource Sanitization Middleware:** `sanitize_external_links_to_text` strips external scripts, remote stylesheets, and active anchors before visual review, and stops sanitize/correct oscillation via `external_resource_recurrence_stopped`.
- **Durable Queue & Live Trace (`document_ingestion_workflow/`):**
  ```text
  React 19 SSE UI (sandboxed iframe + strict CSP)
       │
       ▼
  aiohttp API -> SQLite run/event store -> ElasticMQ (SQS API) -> worker.py -> crawl_dir/runs/
  ```
  API and worker containers can restart without losing queued jobs or SSE trace history; removing `SQS_ENDPOINT_URL` swaps ElasticMQ directly to AWS SQS.
- **Calibrated Verification Gate (`qc-report.json`):** Neither structural verification nor an LLM-as-a-judge auto-promotes to `crawl_dir/reviewed/`. A run passes only when `structural_errors == []`, every page has `final_error_count == 0`, and `final.html` / `page.md` exist on disk.

---

## Key Takeaways for Part 3
1. A vision LLM requires layout and schema to eliminate hallucinations. Tables have both a layout(bounding box of the table) and a schema(column headers and num columns). Both of these can be replicated with deterministic code and a spec file to make archiving reproducible. 
2. **Separate Layout (bounding boxes, ruling lines, canvas coordinates) from Schema (columns, named cells, chart series)** before calling any LLM. You can send a layout with schema before the HTML correction loop or have the LLM figure it out. The LLM will return a layout and schema in the response. The LLM will infer a bounding box. 
3. Once verified, freeze the output into a SHA-256-pinned spec file and python code per group. You only need harness code per group of geha tables not a single python program per coverage policy.  (`figure-specs/`, `specs/ocr_pages/`, `bill_of_lading` schema) and replicate HTML in deterministic Python for `$0`.
4. **Never trust visual review without a text-only filter:** stripping CSS/font diffs (`ignored_css_errors`) and grounding crops in PyMuPDF `native-evidence.json` prevents oscillation and hallucinated numbers.
5. **Convert charts into adjacent semantic tables** so quantitative figures become storable retrievable evidence for downstream RAG. Remove the visual histogram with annotaed text with table. Make it clear to the user the ground truth is preserved as a fancy histogram with annotated text but the search element is replaced with a table. 

---

