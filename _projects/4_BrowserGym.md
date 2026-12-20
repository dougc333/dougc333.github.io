---
layout: page
title: "BrowserGym × DeepSeek: Automating MiniWoB++ and WebArena"
description: Setting up DeepSeek V4.1 Flash as a vision-grounded RL browser controller over MiniWoB++ and WebArena, with step-by-step Chromium execution sequences and trajectory-to-BC export
img: assets/img/browsergym/browsergym_cover.png
importance: 1
category: Browser Automation
math: true
toc:
  sidebar: left
---

**Source Repository:** [github.com/dougc333/BrowserGym](https://github.com/dougc333/BrowserGym) (`llm_controller_demo/`, `browsergym/miniwob/`, `browsergym/webarena/`, `demo_agent/`)

---

## Overview

Web-agent benchmarks like **MiniWoB++** and **WebArena** turn a live Chromium browser into a Gymnasium reinforcement-learning environment. At every step $t$, the environment emits an observation $o_t$ (the page's flattened accessibility tree with interactive `[bid]` tags, open tabs, error feedback, and an optional screenshot), the LLM policy $\pi(a_t \mid o_t, h_t)$ produces a single executable action $a_t$, and the environment steps Playwright forward to return $(o_{t+1}, r_t, \text{done})$ with sparse binary reward $r_t \in \{0, 1\}$.

In [`llm_controller_demo/`](https://github.com/dougc333/BrowserGym/tree/main/llm_controller_demo), we wire **DeepSeek** (`deepseek/deepseek-v4.1-flash` via the OpenAI-compatible Nous Portal API) into a real-time **FastAPI + WebSocket + React 19** control studio so you can:

1. **Watch DeepSeek drive Chromium live** (step-by-step with human approval/DAgger corrections, or unsupervised in Autopilot mode).
2. **Switch seamlessly between DOM `[bid]` actions and pixel-coordinate vision actions** using a 50 px red coordinate grid overlaid directly onto each screenshot.
3. **Sequence across MiniWoB++ and WebArena benchmarks** in batch runs while recording every transition into `runs/<episode_id>.json` for Supervised Fine-Tuning (`sft_chat`), Behavior Cloning (`obs_action`), or DPO (`preference`) export.

<div class="row mt-3">
    <div class="col-sm mt-3 mt-md-0">
        {% include figure.liquid loading="eager" path="assets/img/browsergym/deepseek_architecture_loop.png" title="BrowserGym x DeepSeek Controller Architecture" class="img-fluid rounded z-depth-1" zoomable=true %}
    </div>
</div>
<div class="caption">
    End-to-end architecture of <code>llm_controller_demo/</code>: a React 19 + Zustand + Zod frontend communicates over WebSockets with a FastAPI bridge, which marshals Playwright's synchronous API onto one dedicated <code>EnvWorker</code> OS thread and queries DeepSeek through <code>NousPolicy</code>.
</div>

### Key Architectural Choices

- **Single-thread Playwright executor (`server/env_worker.py`):** Playwright's sync API cannot run inside an `asyncio` event loop, and BrowserGym keeps one global Playwright instance bound to the thread that created it. All `env.reset()` and `env.step()` calls run inside a process-wide `ThreadPoolExecutor(max_workers=1)` while FastAPI stays asynchronous around it.
- **Hybrid Action Space (`HighLevelActionSet`):** Configured with `subsets=["chat", "tab", "nav", "bid", "coord", "infeas"]`. When DOM elements exist, DeepSeek emits `click("14")` or `fill("16", "cierra")`; on canvas/SVG widgets with no accessible nodes (like `tic-tac-toe`, `draw-line`, or `drag-box`), it falls back to `mouse_click(x, y)` and `mouse_drag_and_drop(x1, y1, x2, y2)`.
- **50 px Red Coordinate Grid (`annotate_screenshot`):** Whenever vision is enabled, `policies.py` draws semi-transparent red grid lines every 50 px labeled along the top ($x$) and left ($y$) edges, and stores that exact annotated JPEG inside the saved trajectory prompt so SFT exports match inference 1:1.
- **Strict Wire Validation (`protocol.py` ↔ `schemas.ts`):** Every WebSocket command (`reset`, `think`, `act`, `run`, `batch`, `pause`, `cancel`) and server event is validated with Pydantic on the backend and Zod on the frontend.

---

## Step 1: Install BrowserGym and the Controller Studio

BrowserGym pins **Playwright 1.44**, which requires **Python 3.10–3.12** (plus **Node 20+** for the React frontend).

```bash
git clone https://github.com/dougc333/BrowserGym.git
cd BrowserGym/llm_controller_demo

# Create a Python 3.12 virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install BrowserGym core + miniwob, FastAPI bridge deps, Chromium, and web UI packages
make install
```

> **Python 3.13 fallback:** If you only have Python 3.13 installed, install BrowserGym without pinned Playwright deps first:
> `pip install --no-deps -e ../browsergym/core -e ../browsergym/miniwob && pip install playwright gymnasium numpy pyparsing Pillow beautifulsoup4 "lxml<6" && playwright install chromium`

---

## Step 2: Configure DeepSeek as the LLM Policy

`server/policies.py` implements `NousPolicy`, an OpenAI-compatible `/v1/chat/completions` client pre-configured with DeepSeek models (defaulting to `deepseek/deepseek-v4.1-flash`, which supports both vision inputs and configurable reasoning effort).

### Option A — DeepSeek via Nous Portal (Default in this Repo)

```bash
export NOUS_API_KEY="your-nous-portal-key"
export NOUS_BASE_URL="https://inference-api.nousresearch.com/v1"
export NOUS_MODEL="deepseek/deepseek-v4.1-flash"
export NOUS_REASONING_EFFORT="low"   # low | high | xhigh | max ("" = provider default)
export NOUS_TIMEOUT_SECONDS="120"
```

The UI policy picker exposes `deepseek/deepseek-v4.1-flash` (vision-enabled), `deepseek/deepseek-v4-flash-vision-exp` (vision-enabled), and text-only / cheap alternatives (`qwen/qwen3.7-flash`, `tencent/hy4-flash:free`, etc.). Non-vision models are automatically guarded in `_nous_is_vision(model)`: if a text-only model such as `deepseek/deepseek-v4-pro` is selected while **Send screenshot** is checked, the bridge strips the image before calling the API to prevent HTTP 400 errors.

### Option B — Pointing `NousPolicy` Directly at the DeepSeek API

Because `NousPolicy` speaks standard OpenAI Chat Completions (`POST {NOUS_BASE_URL}/chat/completions`), you can also point it directly at DeepSeek's hosted endpoint with zero code changes:

```bash
export NOUS_API_KEY="sk-your-deepseek-api-key"
export NOUS_BASE_URL="https://api.deepseek.com/v1"
export NOUS_MODEL="deepseek-chat"        # or deepseek-reasoner
export NOUS_REASONING_EFFORT=""          # omit Nous-specific reasoning_effort header
```

### Prompt Format & Action Decoder

At every step, `build_prompt()` packages the goal, open tabs, visible AXTree, `HighLevelActionSet` reference, prior action history (including any Playwright error trace), and the grid-annotated screenshot. DeepSeek replies in a compact two-tag protocol parsed by `parse_response()`:

```xml
<thinking>The dot is at approximately (78, 160). I need to draw a vertical line through it by dragging from above to below at the same x-coordinate.</thinking>
<action>mouse_drag_and_drop(78, 90, 78, 235)</action>
```

> **Guardrail on reasoning token exhaustion:** In `NousPolicy.__call__`, `max_tokens` is set to `4096`. If `finish_reason == "length"` with empty content (reasoning consumed the full output budget), the server raises an explicit `RuntimeError` instead of silently emitting `noop()`.

---

## Step 3: Set Up and Automate MiniWoB++

MiniWoB++ runs 100% locally from static HTML files—no Docker containers required.

### 3.1 Clone the Pinned MiniWoB++ Commit

```bash
# From BrowserGym/llm_controller_demo/
make miniwob
```

This runs the root Makefile target `setup-miniwob`, which clones `Farama-Foundation/miniwob-plusplus`, resets it to commit `7fd85d71a4b60325c6585396ec4f48377d049838` for reproducibility, and appends `MINIWOB_URL` to `.env`:

```bash
export MINIWOB_URL="file:///path/to/BrowserGym/miniwob-plusplus/miniwob/html/miniwob/"
```

### 3.2 Launch the Interactive Studio & Benchmark Runner

```bash
# Starts FastAPI bridge on :8000 and Vite dev UI on :5173
make dev

# Or build once and serve both API + UI from http://localhost:8000
make serve
```

Inside the UI at `http://localhost:5173`:

1. **Live Episode tab:** Choose `miniwob.tic-tac-toe` (or any of the 125 MiniWoB tasks), select **Policy π = Nous** → `deepseek/deepseek-v4.1-flash`, toggle **Show Chromium window** to watch the live browser, and toggle **Send screenshot** for canvas/spatial tasks. Click **env.reset()**, then **Propose** → **Approve & step**, or click **Autopilot** to let DeepSeek drive the whole episode automatically.
2. **Benchmark Runner tab:** Select the `miniwob` benchmark, check multiple tasks (or click **select all shown**), configure **Seeds (first × count)** and **Max steps** (set to `15–20` for calendar/flight tasks), and click **Run N episodes**. Every episode is persisted under `llm_controller_demo/runs/<timestamp>-<id>.json`.

### 3.3 Headless CLI Batch Sweeps (`demo_agent/run_demo.py`)

If you want to sweep all MiniWoB tasks sequentially from the terminal with Playwright's visual action overlays enabled (`--visual_effects true`), BrowserGym also includes `demo_agent/run_demo.py` (uses the standard `openai` SDK, configurable via `OPENAI_BASE_URL` + `OPENAI_API_KEY`):

```bash
cd ../demo_agent
export OPENAI_BASE_URL="https://inference-api.nousresearch.com/v1"
export OPENAI_API_KEY="$NOUS_API_KEY"

python run_demo.py \
  --model_name deepseek/deepseek-v4.1-flash \
  --all_miniwob true \
  --max_steps 15 \
  --use_axtree true \
  --use_screenshot true \
  --delay_between_tasks 2.0
```

---

## Step 4: Set Up and Automate WebArena (and WebArena Verified)

Unlike MiniWoB++, **WebArena** evaluates agents across six full-stack self-hosted web applications (OneStopShop e-commerce, Magento Admin, Postmill/Reddit, GitLab, Kiwix Wikipedia, and OpenStreetMap). `llm_controller_demo/server/env_worker.py` automatically discovers `browsergym.webarena` and `browsergym.webarena_verified` on startup as soon as the packages are installed and their environment variables are exported.

### 4.1 Deploy the WebArena Docker Services

Provision a Linux VM (recommended: 32 GB+ RAM, 200 GB+ disk) using either:

- **Option 1 (Official Docker stack):** Follow [web-arena-x/webarena `environment_docker/README.md`](https://github.com/web-arena-x/webarena/blob/main/environment_docker/README.md).
- **Option 2 (Recommended by BrowserGym):** Use [gasse/webarena-setup](https://github.com/gasse/webarena-setup/tree/main/webarena), which exposes customizable domain ports plus a remote `WA_FULL_RESET` endpoint so BrowserGym can reset stateful databases between episodes.

### 4.2 Install `browsergym-webarena` and Tokenizer Data

From your active `.venv`:

```bash
# Install WebArena from the local BrowserGym monorepo
pip install -e ../browsergym/webarena

# Required NLTK sentence tokenizer for WebArena evaluation
python -c "import nltk; nltk.download('punkt_tab')"

# Optional: also install WebArena Verified (812 cleaned tasks + 258-task hard subset)
pip install git+https://github.com/ServiceNow/webarena-verified
pip install -e ../browsergym/webarena_verified
```

### 4.3 Export the `WA_*` Environment Variables

BrowserGym requires the `WA_` prefix on all seven WebArena endpoints (checked in `browsergym/webarena/src/browsergym/webarena/instance.py`):

```bash
BASE_URL="http://<YOUR_WEBARENA_HOST>"   # e.g. http://10.0.0.15 or your cloud VM hostname

export WA_SHOPPING="$BASE_URL:8082/"
export WA_SHOPPING_ADMIN="$BASE_URL:8083/admin"
export WA_REDDIT="$BASE_URL:8080"
export WA_GITLAB="$BASE_URL:9001"
export WA_WIKIPEDIA="$BASE_URL:8081/wikipedia_en_all_maxi_2022-05/A/User:The_other_Kiwix_guy/Landing"
export WA_MAP="$BASE_URL:443"
export WA_HOMEPAGE="$BASE_URL:80"

# Set if your WebArena deployment exposes the remote reset service; leave empty otherwise
export WA_FULL_RESET="$BASE_URL:7565"

# Required ONLY for WebArena's built-in evaluation judge (llm_fuzzy_match uses GPT-4)
export OPENAI_API_KEY="sk-your-openai-key"
```

> **Running a single WebArena site (e.g., Shopping or Reddit only):** With `browsergym.webarena_verified`, you can set unused site URLs to `"todo"` and filter tasks by domain in Python (`task_metadata("webarena_verified").groupby("sites").get_group("shopping")`) or benchmark against `bgym.DEFAULT_BENCHMARKS["webarena_verified_hard"]()`.

### 4.4 Run DeepSeek on WebArena Through the Same Controller

Restart `make dev` (or `make serve`) after exporting the `WA_*` variables:

1. `EnvWorker` imports `browsergym.webarena` and `browsergym.webarena_verified` automatically—`webarena` and `webarena_verified` now appear in the **Benchmark Runner** dropdown alongside `miniwob`.
2. **Raise `Max steps` to `30–50`:** WebArena tasks routinely span multi-page searches, filters, pagination, and cross-tab workflows (unlike 1–5 step MiniWoB micro-tasks).
3. **Set `NOUS_REASONING_EFFORT="high"`** (or choose `high` in the UI Reasoning dropdown) for complex multi-site planning, and enable **Send screenshot** for map/storefront layout disambiguation.
4. Click **Run episodes**: DeepSeek steps through each `(task, seed)` pair in Chromium, logs every AXTree + screenshot + thought + action to `runs/<id>.json`, and computes live pass rate per task.

---

## Watching DeepSeek Control the Browser: Recorded Benchmark Sequences

All sequences below are rendered directly from **actual recorded Chromium frames, 50 px red-grid images, `<thinking>` traces, and `<action>` calls** stored in `/Users/dc/BrowserGym/llm_controller_demo/runs/` using `deepseek/deepseek-v4.1-flash`.

### Sequence 1: Pure Coordinate Visual Control (`miniwob.tic-tac-toe` — 4-Step Win)

In `miniwob.tic-tac-toe`, the 3×3 game board is drawn without interactive DOM `[bid]` nodes on the empty squares. DeepSeek inspects the screenshot, detects the absence of `[bid]` elements, and plays the entire game via raw `mouse_click(x, y)` coordinates—opening center, setting a top-left fork, blocking O's bottom-row threat, and closing the diagonal for `reward = 1.0`.

<div class="row mt-3">
    <div class="col-sm mt-3 mt-md-0">
        {% include figure.liquid loading="eager" path="assets/img/browsergym/seq_tic_tac_toe.png" title="DeepSeek controlling Chromium on miniwob.tic-tac-toe across 4 steps" class="img-fluid rounded z-depth-1" zoomable=true %}
    </div>
</div>
<div class="caption">
    Real 4-step Chromium sequence from run <code>20261122-185349-8c10b3.json</code> (<code>deepseek/deepseek-v4.1-flash</code>). Crosshairs mark the exact pixel coordinates emitted by DeepSeek at each turn: <code>(112, 195)</code> → <code>(74, 128)</code> → <code>(55, 243)</code> → <code>(200, 132)</code>.
</div>

### Sequence 2: 50 px Red-Grid Vision, Visual Self-Correction & AXTree Handoff (`draw-line` & `drag-box`)

When **Send screenshot** is enabled, `annotate_screenshot(step=50)` overlays labeled pixel axes onto the viewport so DeepSeek reads coordinates directly rather than guessing.

- **Row A (`miniwob.draw-line`):** On `t=0`, DeepSeek drags vertically at `x = 78` (`mouse_drag_and_drop(78, 90, 78, 235)`). On `t=1`, it inspects the rendered line against the purple dot, recognizes *"The existing line is slightly left of the dot"*, and **visually self-corrects** with `mouse_drag_and_drop(80, 80, 80, 240)`. On `t=2`, it switches seamlessly from pixel coordinates back into DOM `[bid]` space with `click("14")` (Submit) for `reward = 1.0`.
- **Row B (`miniwob.drag-box`):** DeepSeek reads both bounding boxes off the red grid—small red box `'s'` at `(88–128, 100–140)` and large blue box `'L'` at `(128–212, 133–228)`—executes `mouse_drag_and_drop(108, 120, 170, 180)`, visually verifies full containment on `t=1`, and clicks `click('19')` to submit.

<div class="row mt-3">
    <div class="col-sm mt-3 mt-md-0">
        {% include figure.liquid loading="eager" path="assets/img/browsergym/seq_vision_grid_actions.png" title="50px Red-Grid Vision Self-Correction on draw-line and drag-box" class="img-fluid rounded z-depth-1" zoomable=true %}
    </div>
</div>
<div class="caption">
    Actual grid-annotated inputs seen by DeepSeek on <code>miniwob.draw-line</code> (<code>20261123-044304-c68564.json</code>) and <code>miniwob.drag-box</code> (<code>20261123-065633-7ded75.json</code>), with cyan arrows marking the emitted <code>mouse_drag_and_drop</code> vectors before handing off to AXTree <code>click(bid)</code>.
</div>

### Sequence 3: Fast AXTree Form Sequencing & Live Playwright Error Recovery (`login-user` & `book-flight`)

On pure DOM forms, text-only AXTree control is both fast and token-efficient: `miniwob.login-user` completes in **3 steps / 6.4 s total** (`fill('16', 'cierra')` → `fill('19', '11L')` → `click('20')`, using just 36–55 output tokens per step).

On complex widgets like `miniwob.book-flight`, BrowserGym feeds `last_action_error` directly back into the next prompt. When `fill('25', '12/05/2016')` triggers `TimeoutError: Locator.fill: Timeout 500ms exceeded` on `t=3`, DeepSeek diagnoses that `[25]` is a `readonly` datepicker, recovers on `t=4` with `click('25')` to open the calendar popup, and selects gridcell `'5'` (`click('81')`) on `t=5`.

<div class="row mt-3">
    <div class="col-sm mt-3 mt-md-0">
        {% include figure.liquid loading="eager" path="assets/img/browsergym/seq_forms_and_recovery.png" title="AXTree Form Automation on login-user and Playwright Error Recovery on book-flight" class="img-fluid rounded z-depth-1" zoomable=true %}
    </div>
</div>
<div class="caption">
    Top: 3-step AXTree-only completion of <code>miniwob.login-user</code> (<code>20261123-093913-45555c.json</code>). Bottom: live error diagnosis and recovery on <code>miniwob.book-flight</code> (<code>20261123-063548-5df306.json</code>) after Playwright rejects <code>fill()</code> on a readonly date input.
</div>

---

## Empirical Results Across 37 Saved DeepSeek Episodes

Across **37 recorded DeepSeek episodes** (35 on `deepseek/deepseek-v4.1-flash`, 2 on `deepseek/deepseek-v4-pro`, **149 total browser steps**), DeepSeek solved **29 / 37 (78.4%)**, achieving **100% pass rate on 10 of 14 tasks** and **8 / 9 (88.9%)** on pure-coordinate `tic-tac-toe`:

| MiniWoB Task | Runs | Passed | Avg Steps | Avg Latency / Step | Avg Tokens (In / Out) | Control Mode |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `miniwob.click-button` | 5 | 5 | 1.0 | 2.44 s | 1,450 / 41 | AXTree `[bid]` |
| `miniwob.draw-line` | 4 | 4 | 2.5 | 4.63 s | 1,832 / 397 | 50 px Grid + `[bid]` |
| `miniwob.click-checkboxes` | 3 | 3 | 2.0 | 2.77 s | 1,819 / 57 | AXTree `[bid]` |
| `miniwob.circle-center` | 2 | 2 | 2.0 | 3.58 s | 1,689 / 221 | 50 px Grid + `[bid]` |
| `miniwob.enter-text` | 2 | 2 | 2.0 | 2.83 s | 1,697 / 72 | AXTree `[bid]` |
| `miniwob.buy-ticket` | 1 | 1 | 1.0 | 1.90 s | 1,945 / 100 | AXTree `[bid]` |
| `miniwob.choose-list` | 1 | 1 | 2.0 | 2.78 s | 1,568 / 104 | AXTree `[bid]` |
| `miniwob.copy-paste` | 1 | 1 | 2.0 | 4.50 s | 1,922 / 317 | AXTree `[bid]` |
| `miniwob.drag-box` | 1 | 1 | 2.0 | 8.73 s | 1,829 / 974 | 50 px Grid + `[bid]` |
| `miniwob.login-user` | 1 | 1 | 3.0 | 2.14 s | 1,641 / 43 | AXTree `[bid]` |
| `miniwob.tic-tac-toe` | 9 | 8 | 4.4 | 18.03 s | 1,856 / 2,001 | Pure Vision `(x, y)` |
| `miniwob.book-flight` | 1 | 0 | 10.0 | 2.97 s | 2,262 / 134 | Hit `max_steps=10` |
| `miniwob.choose-date` | 4 | 0 | 10.0 | 3.29 s | 2,946 / 138 | Hit `max_steps=10` |
| `miniwob.choose-date-nodelay` | 2 | 0 | 10.0 | 3.43 s | 2,687 / 124 | Hit `max_steps=10` |
| **Total** | **37** | **29 (78.4%)** | **4.0** | — | — | **149 steps recorded** |

### Why Did All 7 Failures Occur on Datepickers & Flight Booking?

Inspecting `20261123-063042-45dde1.json` (`miniwob.choose-date`, goal: `Select 03/17/2016`) reveals a clean horizon-budget bottleneck rather than a reasoning error:

- `t=0`: Attempts `fill('17', '03/17/2016')` → `TimeoutError` (readonly input).
- `t=1`: Immediately diagnoses the readonly widget and clicks `[17]` to open the calendar (starts at **December 2016**).
- `t=2..9`: Accurately counts backwards one month per step (`Dec → Nov → Oct → Sep → Aug → Jul → Jun → May`) with zero misclicks, before hitting the default `max_steps=10` ceiling two clicks short of March!

Reaching March from December requires **12 steps minimum** (`open` + 9 `Prev` clicks + `day 17` + `Submit`). Raising `Max steps` to `20` on MiniWoB datepickers—and `30–50` on WebArena—eliminates horizon truncation.

---

## Closing the Loop: From Benchmark Runs to Training Data

Every episode saved to `llm_controller_demo/runs/*.json` can be filtered and exported directly from the **Trajectories → BC** tab in three formats:

| Export Format | Row Granularity | Intended Training Use |
| --- | --- | --- |
| `sft_chat` | 1 row per step | Multimodal SFT: `system` + `user` (exact AXTree + 50 px grid JPEG) → `assistant` (`<thinking>...</thinking><action>...</action>`) |
| `obs_action` | 1 row per step | Classic Behavior Cloning / Decision Transformer with discounted return-to-go $G_t = \sum_{k=t}^{T} \gamma^{k-t} r_k$ |
| `preference` | 1 row per human override | DAgger / DPO pairs where `chosen` = human-edited action and `rejected` = model's original proposal |

### Companion Experiments in This Repository

Beyond `llm_controller_demo/`, the `/Users/dc/BrowserGym` fork houses three companion research harnesses built on the same BrowserGym stack:

- **`memory_agent/`** — CoALA memory ablation (`none`, `working`, `episodic`, `procedural` via AWM workflows & Reflexion) on MiniWoB train/test seed splits.
- **`curriculum/`** — Difficulty-aware RL task curriculum (GRPO / DAPO $p(1-p)$ weighting) comparing `axtree`, `som` (Set-of-Marks), and raw `pixels` modalities.
- **`travel_gym/`** — Custom SQLite-backed flight-booking sandbox with ground-truth cheapest-fare rewards, working-memory scratchpad notes, and SFT trajectory export.
