---
layout: page
title: "Data Pipeline Part 1: Directory Structure and Promotion gates. "
description: Building an immutable, SHA-256 content-addressed directory structure with promotion gates for downstream Search, MCP Servers, tools and agentic apps. This prevents lost metadata, corruption of source data, less adminstrative burden for version control by establishing all runs to be saved. Promotion gates after review is the gold medal. Bronze is the downloaded source file, the original provided data. Silver is processed data ready for LLM as a judge review or human review. 
img: assets/img/datapipeline/part1_cover_architecture.png
importance: 1
category: data pipelines
math: true

---

** This was written by a human.

# A Directory Structure
The goal of a directory structure is to:
** preserve the original content and to prevent the original from deletion or modification defined as a bronze layer. A review gate to verify similar documents are clustered together to aid in duplicate detection and deterministic processing code. 
** runs/ workflow pipeline results 
** src/ for pipeline tools called by agents and React UI to promote pdfs which become chunks and idexes from bronze to silver to gold.  
```text
crawl_dir/
|-- bugs.            #
|-- cache            #
|-- coverage_tables. #
|-- data             #
|-- examples         
|-- index            # SQLite BM25 inverted index. Not sccale
|-- raw              # crawled storage, original source
|-- reports.         #
|-- reviewed         # gold promotion, copied from runs
|-- runs             # pipeline 
|-- src              # tools and MCP Server
|-- stats            # 
|-- stats_app        #
|-- tests            #
|-- verified.        #
```


# runs
A run is a workflow processing step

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

# index. AN index is a BM25 inverted index for each year. 
```text
index/
└── plans/
    ├── fedvip-2025.sqlite  … fedvip-2027.sqlite   (dental / FEDVIP)
    ├── fehb-2025.sqlite    … fehb-2027.sqlite     (FEHB medical)
    └── pshb-2025.sqlite   … pshb-2027.sqlite     (PSHB medical)
```

This is for a small number of documents; not a lucene or Solr inverted index. 


SQLite TABLE SCHEMA
SQLite databases, one per plan type × year (2025, 2026, 2027). Each has the same schema:

Table
documents	doc metadata: sha256, rel_path, label, pages, passage_count
meta	build info: built_at (2026-12-23), built_by (dc)
passages	the chunked text — one row per passage: sha256, page, section, body
passages_content	content store (id, c0…c3)
passages_data	compressed binary blocks (id, block)
passages_docsize	per-passage sizes
passages_idx	inverted index — segid, term (bytes), pgno — maps each term to the segments/pages that contain it
passages_config	version (4)


The passages_idx table is the inverted index — term → segment/page — which is the part BM25 would use at search time. But the overall system is a passage index: documents are chunked into passages (by page + section), those passages are stored, and an inverted index is built over them. That's a search index backing BM25-style retrieval, not a raw BM25 inverted index by itself — you'd still need the scoring logic (TF/IDF/BM25 ranking over the indexed terms against the passage corpus) on top.


The documents indexed are the GEHA plan PDFs under raw/ (dental/FEDVIP brochures and guides, FEHB medical brochures/SBCs, PSHB medical brochures/SBCs) for 2025–2027. The passages table shows the actual text — e.g. fedvip-2027 has passages like "Dental benefits overview", "Table of contents", etc.

# Promotion to Gold; copied to reviewed from runs/. Prechunking
```text
reviewed/
├── coverage-policies/          (26 MB, 34 policies)
│   ├── .gitkeep                (empty placeholder)
│   │
│   ├── geha-coverage-policy-bendamustine/
│   │   └── 1f6c02199c24/       ← 12-char prefix of source PDF's SHA-256
│   │       ├── approvals.json
│   │       ├── manifest.json
│   │       ├── source.pdf      ← the original policy PDF
│   │       ├── pages/
│   │       │   ├── page-001.html   ← rendered page
│   │       │   ├── page-001.md     ← extracted text (markdown)
│   │       │   ├── page-002.html
│   │       │   ├── page-002.md
│   │       │   └── ...
│   │       └── tables/
│   │           ├── table-001.html  ← rendered table
│   │           ├── table-001.json  ← structured table (headers, rows, bbox)
│   │           ├── table-002.html
│   │           └── table-002.json
│   │
│   ├── geha-coverage-policy-bevacizumab/
│   │   └── de7ee4bfdb18/
│   │       └── ...
│   │
│   └── ... (32 more, through geha-coverage-policy-ziihera/)
│
├── dental/                     (empty — .gitkeep only)
└── medical/                    (empty — .gitkeep only)
```
Reviewed contains the promoted gold version of extracted pages. A LLM call produces an html equivalent in a reACT loop to drive the visual errors to zero maximum 3 loops. Early exit if no errors. Most PDF tables and forms are created as variants of spreadsheets. This allows the conversion to HTML with zero visual errors. In the example above page 1 and page 2, table 1, table 2 are converted in 1 loop. 


# MultiLoop reACT LLM correction 

```text
├── iteration-00.html
├── iteration-00.png
├── iteration-01.html
├── iteration-01.png
├── iteration-02.html
├── iteration-02.png
├── iteration-03.html
└── iteration-03.png
│
├── native-evidence-00.json
├── native-evidence-01.json
├── native-evidence-02.json
└── native-evidence-03.json
│
├── review-raw-00.json
├── review-raw-01.json
├── review-raw-02.json
│
├── source.pdf
├── source.png
│
├── spec-generation-raw.json
├── spec-iteration-00.json
├── spec-iteration-01.json
├── spec-iteration-02.json
└── spec-iteration-03.json
│
└── ▶ review-history.json
```
The figure illustrates the Google Argon LLM finding a bounding box of a figure in 3 iterations. The blue box is the final correct bounding box
{% include figure.liquid path="assets/img/datapipeline/ey_bounding_argon.png" title="ey bounding box" class="img-fluid rounded z-depth-1 w-70 mx-auto d-block" %}


Note: the html is not rerendered after each iteration to save LLM API cost. 




# Argon Bounding box detection. 

Argon LLM generates the spec-iteration-00.json to spec-iteration-03.json

The page 004.pdf LLM changes are in native-evidence-00.json → native-evidence-03.json changed from a 56-word garbled extraction → 25-word cleaner span, plus the box shift, and spec-iteration-00.json → spec-iteration-03.json changed its box_pt. 

The HTML iteration from iteration-00.html to iteration-003.html is and png iteration from iteration-00.png to iteration-03.png files stayed the same. 

The auto detected bounding box is used to set the context. 


```text
crawl_dir/guide_tables/
├── guide_harness.py            ← produces the specs (17,959 bytes)
└── specs/                      ← 10 JSON spec files, no subdirs
    ├── 2026-geha-dental-benefits-guide.json         (103,564 bytes)
    ├── 2026-geha-fehb-medical-benefits-guide.json  (123,807 bytes)
    ├── 2026-geha-medicare-benefits-guide.json      ( 87,034 bytes)
    ├── 2026-geha-pshb-medical-benefits-guide.json  ( 80,095 bytes)
    ├── 2026-geha-pshb-medicare-benefits-guide.json ( 77,909 bytes)
    ├── 2027-geha-dental-benefits-guide.json        (108,381 bytes)
    ├── 2027-geha-fehb-medical-benefits-guide.json  (118,092 bytes)
    ├── 2027-geha-medicare-benefits-guide.json      ( 93,286 bytes)
    ├── 2027-geha-pshb-medical-benefits-guide.json  ( 53,681 bytes)
    └── 2027-geha-pshb-medicare-benefits-guide.json ( 50,487 bytes)
```
* What's in each spec file

Every file has the same structure (schema_version 1, produced by guide_harness.py with model_calls: 0 — no language model):

```
{
  "schema_version": 1,
  "document_id": "<guide-stem>",
  "source": { "file": "raw/<path>/<pdf>", "sha256": "…" },
  "made_by": { "harness": "guide_harness.py", "pymupdf": "1.28.2", "model_calls": 0 },
  "pages": [ { page, size, tables[], text_marks[], notes[], amounts_fixed[], problems[] }, ... ]
}
```


Spec files and the associated python code are deterministic code replicating the parse. If a LLM parse was used, the spec or json file and the python harness replicates the LLM call. 
This contains the layout and schema of the document. 
10 JSON spec files — GEHA benefits guides for two plan years:

2026:
File
Plan type
- 2026-geha-dental-benefits-guide.json	Dental (FEDVIP)
- 2026-geha-fehb-medical-benefits-guide.json	FEHB medical
- 2026-geha-medicare-benefits-guide.json	Medicare
- 2026-geha-pshb-medical-benefits-guide.json	PSHB medical
- 2026-geha-pshb-medicare-benefits-guide.json	PSHB Medicare
- 2027-geha-dental-benefits-guide.json	Dental (FEDVIP)
- 2027-geha-fehb-medical-benefits-guide.json	FEHB medical
- 2027-geha-medicare-benefits-guide.json	Medicare
- 2027-geha-pshb-medical-benefits-guide.json	PSHB medical
- 2027-geha-pshb-medicare-benefits-guide.json	PSHB Medicare

All pdf documents should have an associated python harness code and spec/json file

{% include figure.liquid path="assets/img/datapipeline/part1_src_pipeline.png" title="src/ module layout and CLI commands" class="img-fluid rounded z-depth-1" zoomable=true %}

