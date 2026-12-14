---
layout: page
title: "Data Pipeline Part 1: Setting Up crawl_dir"
description: Building an immutable, SHA-256 content-addressed directory structure with promotion gates for downstream RAG, MCP, and evaluation apps
img: assets/img/datapipeline/part1_cover_architecture.png
importance: 1
category: data pipelines
math: true

---
Building an immutable batch, SHA-256 content-addressed directory structure with strict promotion gates for downstream RAG, MCP, and evaluation apps

An immutable batch (or immutable run) is a processing run whose outputs are write-once and never overwritten or edited in place.





**Source Repository:** [github.com/dougc333/geha](https://github.com/dougc333/geha) (`crawl_dir/`)

---

## Why Directory Structure Comes First

With multiple consumers, apps—chunking benchmarks, dental & benefits chatbots, BM25/vector search indexes, an MCP server, and cloud RAG pipelines—all consume the same PDFs, ad-hoc folders (downloads/, output/, tmp/) become:

(`downloads/`, `output/`, `tmp/`) unmanageable. This provides a central repository to add additional features like audit trails:

- Re-running OCR overwrites earlier outputs and destroys provenance.
- Partially extracted or unverified tables silently leak into production vector indexes.
- Large 50–132 page PDFs get re-split on every experiment.
- Upstream PDF updates collide with stale cached artifacts under the same filename.

`crawl_dir/` solves this by enforcing a **Bronze → Silver → Gold** directory boundary where raw inputs are SHA-256 verified, page splits are content-addressed, processing runs are append-only, and **nothing auto-promotes into production**.

{% include figure.liquid path="assets/img/datapipeline/part1_cover_architecture.png" title="crawl_dir canonical architecture and 7 downstream consumers" class="img-fluid rounded z-depth-1" zoomable=true %}
<div class="caption">
  End-to-end <code>crawl_dir</code> lifecycle: immutable <code>raw/</code> PDFs → content-addressed <code>cache/page-splits/</code> → append-only <code>runs/</code> → promotion-gated <code>reviewed/</code> serving 7 downstream consumers via <code>consumer_paths.py</code>.
</div>

---

## Step-by-Step: How to Create `crawl_dir` From Scratch

### 1. Create the Directory Skeleton

```bash
mkdir -p crawl_dir/{raw,cache/page-splits,runs,reviewed,verified,reports/chunk-noise,stats,coverage_tables,src/models,src/pipeline,tests,examples}
mkdir -p crawl_dir/raw/{coverage-policies,medical,dental,forms,research}
mkdir -p crawl_dir/reviewed/{coverage-policies,medical,dental}
```

### 2. Pin Your Source Manifest & Download Atomically

Record canonical URLs and SHA-256 hashes in `crawl_dir/src/documents.json`, then run the atomic downloader:

```bash
cd /Users/dc/geha
/Users/dc/geha/.venv/bin/python /Users/dc/geha/crawl_dir/src/download_geha_docs.py
```

Every download verifies the allowed HTTPS host, checks PDF magic bytes (`%PDF-`), writes atomically, matches SHA-256 against the manifest, skips already-verified files, and writes an audit record to `download_run.json`.

### 3. Run an Immutable Extraction Batch

Process a single PDF into an immutable run directory:

```bash
uv run python -m crawl_dir.src.process_document \
  coverage-policies geha-coverage-policy-bendamustine.pdf \
  --document-version 2025-10-01 \
  --plan-year 2026
```

Or run/resume the full corpus safely (checkpointed after every document in `runs/<batch-id>.json`):

```bash
uv run python -m crawl_dir.src.process_all \
  --batch-id batch-20261009-all \
  --document-version 2026 \
  --plan-year 2026
```

### 4. Profile Corpus Noise Before Indexing

```bash
uv run python -m crawl_dir.src.chunk_noise_report --batch batch-20261009-all
```

### 5. Promote Only Verified Runs to `reviewed/`

```bash
uv run python -m crawl_dir.src.promote_run \
  --run runs/coverage-policies/<document-id>/<run-id>
```

---

## Subdirectory-by-Subdirectory Breakdown

### 1. `raw/` — Immutable Source PDFs (Bronze Layer)

`raw/` holds **only** original multipage PDFs organized into 15 document-family subdirectories (**196 PDFs** total: 54 core SHA-256 pinned GEHA documents, 50 public `advanced_rag` cluster PDFs, plus forms, appeals, and research reports such as the 29-page EY/LIMRA study).

No single-page splits, Markdown, or OCR files ever live here. Every CLI, MCP tool, and demo UI resolves source paths through `resolve_raw_document(family, filename)` in `src/pipeline/artifact_io.py`, which enforces a strict `FAMILIES` allowlist, blocks `../` path traversal, and fails fast if a file's SHA-256 drifts from the manifest (unless `--allow-changed` is passed explicitly).

{% include figure.liquid path="assets/img/datapipeline/part1_raw_dir.png" title="raw/ directory structure and path containment" class="img-fluid rounded z-depth-1" zoomable=true %}
<div class="caption">
  <code>crawl_dir/raw/</code>: 196 immutable source PDFs partitioned across 15 families, guarded by SHA-256 manifest verification and <code>resolve_raw_document()</code>.
</div>

---

### 2. `cache/page-splits/` — Content-Addressed Single-Page Cache

Splitting 50–132 page PDFs repeatedly wastes time and disk churn. `cache/page-splits/<source-sha256>/` stores single-page PDFs once per unique source hash (**57 cached source hashes · 1,875 single-page PDFs**).

Each hash directory contains `page-001.pdf … page-NNN.pdf` plus a `manifest.json` binding `source_sha256`, `page_count`, and every individual page's SHA-256. Subsequent runs validate the cache manifest and hard-link or copy pages into `runs/.../pages/page-NNN/source.pdf`. If an upstream PDF changes under the same filename, its SHA-256 changes and automatically misses the stale cache.

{% include figure.liquid path="assets/img/datapipeline/part1_cache_splits.png" title="cache/page-splits content-addressed layout and manifest" class="img-fluid rounded z-depth-1" zoomable=true %}
<div class="caption">
  <code>crawl_dir/cache/page-splits/</code>: content-addressed page splits keyed by full SHA-256 with per-page checksum verification in <code>manifest.json</code>.
</div>

---

### 3. `runs/` — Append-Only Candidate Runs & Visual QC Lineage

`runs/` is the working Silver layer (**66,058 artifacts** across batches, including 16,059 JSON manifests/traces, 13,601 Playwright PNG renders, and 10,374 candidate HTML pages). Each execution writes into an isolated directory:

```text
runs/<family>/<document-id>/<run-id>/
├── run-manifest.json     # schema_version, plan_year, source_sha256
├── qc-report.json        # structural + visual verification gate
├── input/                # immutable source snapshot & source.sha256
├── pages/page-NNN/       # source.pdf, page.md, page.html, segments/
├── iterations/           # bounded visual HTML correction attempts (<= 6)
├── candidate/            # document.md, chunks.jsonl, tables/, page-content.json
├── events.jsonl          # live SSE / tool execution trace
└── model-usage.jsonl     # per-call token & cost ledger
```

Derived runs (`process_visual_pages.py`) never mutate their parent run; instead, they create a new run directory that records the parent manifest hash. Chunks enforce a soft body budget of 380 tokens and a hard final-input ceiling:

$$
\text{tokens}(\text{chunk\_body}) \le 380, \qquad \text{tokens}(\text{headers} + \text{chunk\_body}) \le 512
$$

{% include figure.liquid path="assets/img/datapipeline/part1_runs_dir.png" title="runs/ immutable run layout and real qc-report.json" class="img-fluid rounded z-depth-1" zoomable=true %}
<div class="caption">
  <code>crawl_dir/runs/</code>: append-only run anatomy (left) and a real <code>qc-report.json</code> (right) holding a 50-page policy in <code>needs_visual_review</code> until all 50 pages pass.
</div>

---

### 4. `reviewed/` & `verified/` — Strict Promotion Gate vs. Legacy Audit Trail

The single most important rule in `crawl_dir` is **zero auto-promotion**:

- **`reviewed/` (Production Gold Layer):** Only `promote_run.py` can write here, and only after verifying `qc-report.json` (`status == "passed"`, `structural_errors == []`), confirming every page has `status` in `{"matched", "passed"}` with integer `final_error_count == 0`, and checking that every `final_html` and `final_markdown` file exists on disk.
- **`verified/` (Legacy Evidence, 820 files):** Retains earlier verification evidence honestly categorized by scope (across the 54 core PDFs: **1** completely page-verified PDF, **31** table-only vision-verified policies, **1** text/reading-order verified 132-page brochure, and **21** pending). Keeping partial evidence in `verified/` prevents unverified layouts from masquerading as gold production data.

- ** `React UI human review vs LLM as Judge` ** For larger corpus sizes, LLM as judge is cost effective if using low cost open wieght model or open weight model running on rented GPU. Spp GPU section for benchmark results. LLM as Judge cannot be run straight out of box. It has to be calibrated and constantly tuned. 

{% include figure.liquid path="assets/img/datapipeline/part1_reviewed_verified.png" title="reviewed/ gold promotion gate vs verified/ legacy evidence" class="img-fluid rounded z-depth-1" zoomable=true %}
<div class="caption">
  <code>reviewed/</code> enforces an explicit deterministic promotion gate; <code>verified/</code> preserves partial/table-only legacy evidence without polluting production indexes.
</div>

---

### 5. `src/` — Orchestration CLIs, Pipeline Primitives & MCP Server

`src/` contains **34 Python modules** split cleanly between thin CLIs / MCP entrypoints and reusable pipeline modules under `src/pipeline/`:

- **Entrypoints:** `download_geha_docs.py`, `process_document.py`, `process_all.py`, `process_visual_pages.py`, `promote_run.py`, `chunk_noise_report.py`, `stats_server.py`, and `consumer_paths.py` (the canonical path resolver imported by all 7 downstream repos).
- **MCP Server (`ingestion_mcp.py`):** Exposes 6 bounded tools (`list_public_pdfs`, `download_public_pdf`, `ingest_scanned_pdf`, `ingest_native_pdf_with_semantic_html_charts`, `ingest_pdf_with_figure_specs`, `segment_document_page`) with preview (`confirm=false`) before execution (`confirm=true`).
- **Privacy-Safe Page Routing (`pipeline/page_content.py`):** Uses **TypeSafe JEV** to classify every page as `narrative`, `table`, `figure`, `mixed`, or `scanned` from non-content layout features only—literal page text and table values never leave the machine.
- **Deterministic Chart Specs (`pipeline/figure_specs.py`):** On the 29-page EY/LIMRA report, authored figure specs verified against native PDF text achieved **26 figures, 0 errors in 56–68 s ($0 model cost)** versus 521–878 s and failed QC under VLM correction loops (~10× faster).

{% include figure.liquid path="assets/img/datapipeline/part1_src_pipeline.png" title="src/ module layout and CLI commands" class="img-fluid rounded z-depth-1" zoomable=true %}
<div class="caption">
  <code>crawl_dir/src/</code>: 34 Python modules separating CLI/MCP orchestration from deterministic extraction, JEV layout routing, and promotion checks.
</div>

---

### 6. `reports/`, `coverage_tables/`, `stats_app/`, `tests/` & `examples/`

Before building retrieval indexes, deterministic diagnostics quantify corpus noise across `batch-20261009-all` (**54 documents, 1,093 pages, 3,197 chunks**):

- **Heavy-tailed document concentration:** Top 10 documents produce **80.7%** of all chunks, scaling near-linearly with page count:

$$
N_{\text{chunks}} \propto N_{\text{pages}}^{1.05}
$$

- **Boilerplate pressure:** Overall boilerplate is **14.4%**, jumping to **24.5%** in `coverage-policies` and **36.7%** in short 3–5 page policies (e.g., `"universal approval criteria:"` repeats across 31 of 35 policies), with a repeated-line rank-frequency slope of `-0.44` (much flatter than Zipf's `-1.0`).
- **Supporting directories:**
  - `coverage_tables/` (**806 files**): table extraction harnesses, rendered PNGs, and full-page HTML diffs.
  - `stats/` + `stats_app/`: per-run `chunk-noise.json` metrics paired with a Vite/TypeScript dashboard served by `stats_server.py`.
  - `tests/` (**8 suites**): contract tests for path containment, chunk-noise heuristics, figure specs, JEV fallback, and promotion gates.
  - `examples/` + `bugs/`: `benefits_document_graph` consumer demo and bug-reproduction notebooks.

{% include figure.liquid path="assets/img/datapipeline/part1_reports_stats_tables.png" title="Corpus diagnostics, coverage_tables, stats_app, and tests" class="img-fluid rounded z-depth-1" zoomable=true %}
<div class="caption">
  Real <code>reports/chunk-noise/summary.md</code> metrics alongside <code>coverage_tables/</code>, <code>stats_app/</code>, <code>tests/</code>, and <code>examples/</code>.
</div>

---

## Key Takeaways for Part 1

1. **Separate immutable input (`raw/`), reusable compute (`cache/`), experimental output (`runs/`), and production gold (`reviewed/`).**
2. **Key caches and runs by `source_sha256`, never by filename alone.**
3. **Require a machine-checked `qc-report.json` gate before promoting artifacts to downstream RAG consumers.**
4. **Profile chunk noise and boilerplate before tuning retrieval**—which directly motivates deduplication and search in Part 2.

---
**Next:** [Data Pipeline Part 2: Agentic Deduplication & Agentic Search →](/projects/2_datapipeline_part2/)
