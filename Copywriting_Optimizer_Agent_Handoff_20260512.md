# Copywriting Optimizer Agent Handoff

Updated: 2026-05-12  
Workspace: `D:\codex_project\Copywriting_optimizer`  
Runtime data root in current local `.env`: `D:\codex_project\Copywriting_optimizer\workspace_runtime_clean`

## 1. Project Purpose

This project is an e-commerce ad copy optimization system.

The system does not simply polish text with a generic LLM. It uses a vertical-specific pipeline:

1. Crawl and curate real JD product/ranking/search samples.
2. Build controlled vocabularies for each vertical.
3. Parse user text/images into structured marketing features.
4. Retrieve similar examples from a Chroma-backed knowledge base.
5. Compute missing pain points, selling points, and emotional hooks.
6. Rewrite the copy into three variants for the user to choose from:
   - `preserve`: conservative, preserve original meaning/style.
   - `conversion`: stronger conversion intent.
   - `style`: stronger language/brand expression.
7. Return explainability data, model routing, timings, retrieval evidence, and preservation checks.

## 1.1 One Sentence For The Next Agent

This is a vertical-aware e-commerce ad copy optimizer: it takes user copy or product image input, extracts controlled marketing features, retrieves similar JD product examples, computes missing marketing dimensions, and returns three constrained rewrite variants with explainability and timing traces.

## 1.2 Current Development Goal

The current phase is evaluation and performance optimization.

The project has already completed:

- Four JD verticals expanded and fully built into KB.
- Haircare line removed from active frontend/mainline.
- Kimi K2.6 model routing added with per-stage instant/thinking controls.
- Evaluation baseline table generated.
- Four-row pilot candidate table generated.

The next agent should focus on:

- Reducing `rewrite` latency.
- Continuing evaluation candidate generation in small batches.
- Producing blind-review tables/questionnaires from the generated candidates.

## 2. Current Mainline Verticals

The active verticals are defined in:

`D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\verticals.py`

Current active verticals:

| vertical_id | Meaning | raw | kb | missing | Status |
| --- | --- | ---: | ---: | ---: | --- |
| `jd_home_fragrance` | JD home fragrance | 123 | 123 | 0 | active |
| `jd_drip_coffee` | JD drip coffee | 92 | 92 | 0 | active |
| `jd_perfume` | JD perfume/fragrance | 93 | 93 | 0 | active |
| `jd_coffee_beans` | JD coffee beans | 91 | 91 | 0 | active |

`taobao_haircare` has been intentionally removed from the mainline:

| vertical_id | Status |
| --- | --- |
| `taobao_haircare` | `is_active=False`, target counts set to `0` |

Do not re-enable haircare unless the user explicitly asks for that vertical again.

## 2.1 Current Data Readiness

All four active verticals are ready for optimization and evaluation input generation:

- Raw rows are fully represented in KB.
- `missing=0` for all active verticals.
- `eval_baseline_input.csv` has 80 rows total, 20 per vertical.
- `eval_candidates_pilot_20260424.csv` has 4 rows total, 1 per vertical, all `ready`.

## 3. Important Paths

### Source Code

| Path | Role |
| --- | --- |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\app.py` | Streamlit frontend |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\api\main.py` | FastAPI backend, main optimize pipeline |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\api\schemas.py` | API request/response schemas |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\llm_client.py` | Kimi/OpenAI-compatible LLM client, prompts, model routing |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\verticals.py` | Vertical definitions, active flags, crawl/search config |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\jd_ranking_crawler.py` | JD ranking/search crawler and CDP browser enrichment |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\vector_db.py` | Chroma wrapper and CSV fallback retrieval |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\selling_points.py` | Selling point preservation/evidence grounding |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\rewrite_strategy.py` | Rewrite style profile and variant refinement |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\settings.py` | Runtime storage path resolution |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\etl\01_crawl.py` | Crawl raw JD samples |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\etl\02_build_vocab.py` | Build controlled vocab |
| `D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\etl\03_build_kb.py` | Build knowledge base rows and Chroma index |

## 3.1 System Architecture

```mermaid
flowchart TD
    User["User: text and optional image"] --> Frontend["Streamlit frontend\nad_copy_optimizer/app.py"]
    Frontend --> API["FastAPI backend\nad_copy_optimizer/api/main.py"]
    API --> Vocab["Controlled vocab loader\nworkspace_runtime_clean/config/<vertical>/controlled_vocab.json"]
    API --> LLMFeature["LLM feature parse\nLLMClient.extract_features"]
    API --> ImageCopy["Optional image copy extraction\nLLMClient.extract_image_copy"]
    LLMFeature --> Guard["Selling point preservation and evidence guard\ncore/selling_points.py"]
    ImageCopy --> Guard
    Guard --> VectorDB["Vector retrieval\ncore/vector_db.py"]
    VectorDB --> KB["Knowledge base CSV + Chroma\nworkspace_runtime_clean/data/<vertical>/"]
    VectorDB --> Diff["Set diff: user features vs top examples\napi/main.py"]
    Diff --> Rewrite["LLM rewrite\nLLMClient.rewrite_copy"]
    Rewrite --> VariantRefine["Variant refinement and preservation check\nrewrite_strategy.py + selling_points.py"]
    VariantRefine --> Response["OptimizeResponse\n3 variants + explainability + timings"]
    Response --> Frontend
```

## 3.2 Data Pipeline Architecture

```mermaid
flowchart LR
    JD["JD ranking/search pages"] --> Crawl["01_crawl.py\njd_ranking_crawler.py"]
    Crawl --> Raw["raw_data.csv"]
    Raw --> VocabBuild["02_build_vocab.py"]
    VocabBuild --> Vocab["controlled_vocab.json"]
    Raw --> KBBuild["03_build_kb.py"]
    Vocab --> KBBuild
    KBBuild --> KBCSV["knowledge_base.csv"]
    KBBuild --> Chroma["Chroma index"]
    KBCSV --> EvalBase["generate_eval_baseline.py"]
    EvalBase --> EvalInput["eval_baseline_input.csv"]
    EvalInput --> EvalCandidates["generate_eval_candidates.py"]
    EvalCandidates --> Pilot["eval_candidates_pilot_*.csv"]
```

## 3.3 Runtime Request Path

Main API endpoint:

`POST /api/v1/optimize`

Request schema:

```json
{
  "Vertical_Id": "jd_home_fragrance",
  "User_Text": "input ad copy",
  "User_Image_URL": "optional http(s) URL or data:image/... base64"
}
```

Response includes:

- `Request_Id`
- `Vertical_Id`
- `Response_Source`
- `Rewrite_Source`
- `Error`
- `User_Features`
- `Image_Copy_Evidence`
- `Missing_PainPoint`
- `Missing_SellingPoint`
- `Missing_Emotion`
- `Top_Matches`
- `Evidence_Summary`
- `Explainability`
- `Selling_Point_Preservation`
- `Strategy_Diagnosis`
- `Optimized_Copy`
- `Copy_Variants`
- `Node_Timings`
- `Total_Seconds`

Health and runtime endpoints:

- `GET /health`
- `GET /api/v1/runtime/stats`

### Scripts

| Path | Role |
| --- | --- |
| `D:\codex_project\Copywriting_optimizer\scripts\start_all.ps1` | Start backend and frontend |
| `D:\codex_project\Copywriting_optimizer\scripts\start_backend.ps1` | Start FastAPI at `127.0.0.1:8000` |
| `D:\codex_project\Copywriting_optimizer\scripts\start_frontend.ps1` | Start Streamlit at `127.0.0.1:8501` |
| `D:\codex_project\Copywriting_optimizer\scripts\expand_jd_verticals.ps1` | One-shot JD sample expansion, KB build, Chroma rebuild, eval baseline generation |
| `D:\codex_project\Copywriting_optimizer\scripts\start_jd_browser.ps1` | Start managed JD browser with CDP at `127.0.0.1:9223` |
| `D:\codex_project\Copywriting_optimizer\scripts\rebuild_chroma_from_kb.py` | Rebuild Chroma from existing KB CSVs |
| `D:\codex_project\Copywriting_optimizer\scripts\generate_eval_baseline.py` | Build eval input baseline from KB |
| `D:\codex_project\Copywriting_optimizer\scripts\generate_eval_candidates.py` | Generate original/system/general-LLM candidate table |
| `D:\codex_project\Copywriting_optimizer\scripts\encoding_audit.py` | Encoding audit helper |

## 3.4 Core Module Responsibilities

`ad_copy_optimizer/api/main.py`

- Owns the online optimization pipeline.
- Validates active vertical readiness.
- Loads vocab, LLM client, vector DB.
- Runs feature parse, optional image extraction, vector recall, gap computation, rewrite, preservation repair.
- Builds explainability payload and timing traces.
- Contains fallback rewrite logic when LLM rewrite fails.

`ad_copy_optimizer/api/schemas.py`

- Pydantic request/response schemas.
- Rejects empty text+image requests.
- Rejects empty base64 image data URLs.

`ad_copy_optimizer/core/llm_client.py`

- OpenAI-compatible client for SiliconFlow/Kimi.
- Contains prompt templates for:
  - controlled vocab generation
  - feature extraction
  - image text extraction
  - three-variant rewrite
- Supports per-stage model routing, timeout, retries, temperature, thinking mode, thinking budget.
- Extracts JSON from model output and validates through Pydantic models.

`ad_copy_optimizer/core/vector_db.py`

- Chroma abstraction.
- Falls back to `knowledge_base.csv` retrieval when needed.
- Embeds semantic marketing dimensions, not raw fact-only fields.

`ad_copy_optimizer/core/selling_points.py`

- Builds preservation object from source text/image evidence.
- Grounds feature extraction to visible evidence.
- Checks whether rewrite lost important original selling points.
- Repairs conversion variant lightly when preservation fails.

`ad_copy_optimizer/core/rewrite_strategy.py`

- Infers rewrite style profile.
- Refines the three output variants so they have clear differences.
- Reduces aggressive gap injection for high-density original copy.

`ad_copy_optimizer/core/verticals.py`

- Source of truth for vertical IDs.
- Defines JD ranking URLs, search keywords, target counts, filters, active flags.

`ad_copy_optimizer/core/settings.py`

- Resolves runtime root.
- Current `.env` points to `workspace_runtime_clean`.
- Provides standard paths for raw data, KB, controlled vocab, Chroma, logs.

`ad_copy_optimizer/core/jd_ranking_crawler.py`

- Handles JD ranking pages and JD search pages.
- Supports browser/CDP enrichment through `127.0.0.1:9223`.
- Includes diagnostic hooks for login state and page timing.

### Runtime Data

Current runtime root:

`D:\codex_project\Copywriting_optimizer\workspace_runtime_clean`

For each active vertical:

| File | Pattern |
| --- | --- |
| Raw samples | `workspace_runtime_clean\data\<vertical_id>\raw_data.csv` |
| Knowledge base | `workspace_runtime_clean\data\<vertical_id>\knowledge_base.csv` |
| Chroma index | `workspace_runtime_clean\data\<vertical_id>\chroma\` |
| Controlled vocab | `workspace_runtime_clean\config\<vertical_id>\controlled_vocab.json` |

Global Chroma directory also exists at:

`D:\codex_project\Copywriting_optimizer\workspace_runtime_clean\data\chroma`

## 3.5 Current Runtime Tree Summary

```text
D:\codex_project\Copywriting_optimizer
|-- ad_copy_optimizer
|   |-- app.py
|   |-- api
|   |   |-- main.py
|   |   `-- schemas.py
|   |-- core
|   |   |-- jd_ranking_crawler.py
|   |   |-- llm_client.py
|   |   |-- models.py
|   |   |-- rewrite_strategy.py
|   |   |-- selling_points.py
|   |   |-- settings.py
|   |   |-- vector_db.py
|   |   `-- verticals.py
|   `-- etl
|       |-- 01_crawl.py
|       |-- 02_build_vocab.py
|       `-- 03_build_kb.py
|-- scripts
|   |-- expand_jd_verticals.ps1
|   |-- generate_eval_baseline.py
|   |-- generate_eval_candidates.py
|   |-- rebuild_chroma_from_kb.py
|   |-- start_all.ps1
|   |-- start_backend.ps1
|   `-- start_frontend.ps1
|-- workspace_runtime_clean
|   |-- config
|   |-- data
|   `-- reports
|-- .env
|-- .env.example
|-- README.md
`-- requirements.txt
```

### Reports

| Path | Current Meaning |
| --- | --- |
| `D:\codex_project\Copywriting_optimizer\workspace_runtime_clean\reports\eval_baseline_input.csv` | 80 eval inputs, 20 per active vertical, status `pending` |
| `D:\codex_project\Copywriting_optimizer\workspace_runtime_clean\reports\eval_candidates_pilot_20260424.csv` | 4 pilot eval candidate rows, 1 per vertical, all `ready` |
| `D:\codex_project\Copywriting_optimizer\workspace_runtime_clean\reports\kimi26_chain_smoke_20260424.json` | Kimi 2.6 real chain smoke test |
| `D:\codex_project\Copywriting_optimizer\workspace_runtime_clean\reports\kimi26_chain_smoke.json` | Earlier Kimi smoke artifact |
| `D:\codex_project\Copywriting_optimizer\workspace_runtime_clean\reports\encoding_audit.md` | Encoding audit output |

## 4. Environment And Secrets

Do not include `.env` in any handoff bundle.

Use:

`D:\codex_project\Copywriting_optimizer\.env.example`

Important current `.env.example` model settings:

```env
KIMI_BASE_URL=https://api.siliconflow.cn/v1
KIMI_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_THINKING_MODE=instant
KIMI_THINKING_PARAM_STYLE=auto
KIMI_VOCAB_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_VOCAB_TEMPERATURE=0.1
KIMI_VOCAB_THINKING_MODE=instant
KIMI_FEATURE_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_FEATURE_TEMPERATURE=0.1
KIMI_FEATURE_THINKING_MODE=instant
KIMI_IMAGE_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_IMAGE_TEMPERATURE=0.1
KIMI_IMAGE_THINKING_MODE=instant
KIMI_REWRITE_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_REWRITE_TEMPERATURE=0.35
KIMI_REWRITE_THINKING_MODE=instant
AD_COPY_OPTIMIZER_STORAGE_DIR=workspace_runtime_clean
```

The real `.env` contains a real API key. Keep it local and rotate it if there is any chance it was shared outside the intended local machine.

## 4.1 Required Dependencies

Dependencies are listed in:

`D:\codex_project\Copywriting_optimizer\requirements.txt`

Key packages:

- `fastapi`
- `uvicorn[standard]`
- `streamlit`
- `openai`
- `pydantic`
- `python-dotenv`
- `pandas`
- `chromadb`
- `requests`
- `beautifulsoup4`
- `playwright`
- `Pillow`
- `tenacity`

Recommended setup:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Important caveat from the last check: the shell `python` did not have `pandas`, even though it is in `requirements.txt`. Prefer `.venv\Scripts\python.exe` after bootstrapping.

## 4.2 Environment Variables

Use `.env.example` as the template. Do not paste the real key into docs.

Minimum local `.env` shape:

```env
KIMI_API_KEY=replace_with_real_key
KIMI_BASE_URL=https://api.siliconflow.cn/v1
KIMI_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_FALLBACK_MODEL=
KIMI_HTTP_TIMEOUT=120
KIMI_MAX_RETRIES=2
KIMI_STRUCTURED_ATTEMPTS=3
KIMI_RETRY_WAIT_SECONDS=2
KIMI_TEMPERATURE=0.2
KIMI_THINKING_MODE=instant
KIMI_THINKING_BUDGET=0
KIMI_THINKING_PARAM_STYLE=auto
KIMI_VOCAB_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_VOCAB_TEMPERATURE=0.1
KIMI_VOCAB_THINKING_MODE=instant
KIMI_FEATURE_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_FEATURE_TEMPERATURE=0.1
KIMI_FEATURE_THINKING_MODE=instant
KIMI_IMAGE_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_IMAGE_TEMPERATURE=0.1
KIMI_IMAGE_THINKING_MODE=instant
KIMI_REWRITE_MODEL=Pro/moonshotai/Kimi-K2.6
KIMI_REWRITE_TEMPERATURE=0.35
KIMI_REWRITE_THINKING_MODE=instant
KIMI_REWRITE_THINKING_BUDGET=0
AD_COPY_OPTIMIZER_STORAGE_DIR=workspace_runtime_clean
AD_COPY_OPTIMIZER_API=http://127.0.0.1:8000
JD_BROWSER_CDP_URL=http://127.0.0.1:9223
JD_BROWSER_CDP_PORT=9223
JD_BROWSER_START_URL=https://www.jd.com/
JD_BROWSER_GOTO_TIMEOUT_MS=30000
JD_BROWSER_LIST_WAIT_MS=2500
JD_BROWSER_DETAIL_WAIT_MS=2500
JD_BROWSER_DIAGNOSTICS=0
```

## 4.3 Ports

| Service | URL |
| --- | --- |
| FastAPI backend | `http://127.0.0.1:8000` |
| Streamlit frontend | `http://127.0.0.1:8501` |
| JD managed browser CDP | `http://127.0.0.1:9223` |

## 4.4 Start Commands

Windows one-shot:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
powershell -ExecutionPolicy Bypass -File scripts\start_all.ps1
```

Backend only:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
powershell -ExecutionPolicy Bypass -File scripts\start_backend.ps1
```

Frontend only:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
powershell -ExecutionPolicy Bypass -File scripts\start_frontend.ps1
```

Direct backend command:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
.\.venv\Scripts\python.exe -m uvicorn ad_copy_optimizer.api.main:app --host 127.0.0.1 --port 8000
```

Direct frontend command:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
.\.venv\Scripts\python.exe -m streamlit run ad_copy_optimizer\app.py --server.port 8501 --server.address 127.0.0.1
```

## 4.5 Smoke Test Commands

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Optimize check:

```powershell
$body = @{
  Vertical_Id = "jd_home_fragrance"
  User_Text = "网易严选浴室香氛4瓶装 配方温和 囤货必选 持久留香"
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/api/v1/optimize `
  -ContentType "application/json" `
  -Body $body
```

## 5. Current Model Routing

Implemented in:

`D:\codex_project\Copywriting_optimizer\ad_copy_optimizer\core\llm_client.py`

The LLM client supports per-stage:

- `model`
- `fallback_model`
- `timeout_seconds`
- `sdk_max_retries`
- `structured_attempts`
- `retry_wait_seconds`
- `temperature`
- `thinking_mode`
- `thinking_budget`
- `thinking_param_style`

Current default strategy:

| Stage | Model | Mode | Temperature | Reason |
| --- | --- | --- | ---: | --- |
| `vocab` | `Pro/moonshotai/Kimi-K2.6` | `instant` | 0.1 | Structured extraction, speed first |
| `feature` | `Pro/moonshotai/Kimi-K2.6` | `instant` | 0.1 | Structured parse, avoid drift |
| `image` | `Pro/moonshotai/Kimi-K2.6` | `instant` | 0.1 | OCR/copy extraction only when needed |
| `rewrite` | `Pro/moonshotai/Kimi-K2.6` | `instant` | 0.35 | Three variants, speed first |

The client auto-resolves SiliconFlow to `chat_template_kwargs` thinking parameters. If an extra body fails, it retries without the extra body for the same candidate model.

## 5.1 Model Routing Caveat

Kimi K2.6 is confirmed callable through the project chain, but latency was unstable. Do not assume K2.6 instant mode is always fast enough for batch evaluation. Measure before scaling.

The most important performance fields are returned in `Node_Timings`:

- `feature_parse_seconds`
- `selling_point_guard_seconds`
- `vector_recall_seconds`
- `set_diff_seconds`
- `rewrite_seconds`
- `selling_point_check_seconds`

## 6. Last Verified Chain Status

Verified on 2026-04-24:

- `/health` returned `200`.
- `/api/v1/optimize` returned `200`.
- `Rewrite_Source=llm`.
- `model_routing` showed Kimi K2.6 on all stages.
- Three variants were produced: `preserve`, `conversion`, `style`.

Smoke result file:

`D:\codex_project\Copywriting_optimizer\workspace_runtime_clean\reports\kimi26_chain_smoke_20260424.json`

Important performance observation from that run:

| Metric | Value |
| --- | ---: |
| Total seconds | 141.559 |
| Feature parse seconds | 28.041 |
| Vector recall seconds | 0.564 |
| Rewrite seconds | 107.875 |

Interpretation: the chain is functional, but `rewrite` is the dominant latency bottleneck.

## 6.1 Background Process Status At Handoff

During the latest handoff check, no active `generate_eval_candidates`, `03_build_kb`, or `expand_jd` process was found except the transient PowerShell process used by the check itself.

Before continuing, run:

```powershell
Get-CimInstance Win32_Process |
  Where-Object {
    $_.Name -in @("python.exe","powershell.exe") -and
    $_.CommandLine -match "generate_eval_candidates|03_build_kb|expand_jd|uvicorn|streamlit"
  } |
  Select-Object ProcessId,Name,CommandLine
```

## 7. Evaluation Status

Evaluation scheme:

- Compare original sample, this system's three variants, and generic LLM baseline variants.
- Blind review is recommended.
- The system is designed around three candidate outputs per input, so evaluation should include both variant-level scoring and system-level choice rate.

Existing eval files:

| File | Rows | Status |
| --- | ---: | --- |
| `workspace_runtime_clean\reports\eval_baseline_input.csv` | 80 | 20 per active vertical, ready as eval input |
| `workspace_runtime_clean\reports\eval_candidates_pilot_20260424.csv` | 4 | 1 per active vertical, all `ready` |

The pilot candidates include:

- `original_sample`
- `system_preserve`
- `system_conversion`
- `system_style`
- `llm_preserve`
- `llm_conversion`
- `llm_style`
- `llm_single_best`
- timings and model routing fields

Known issue: generating candidates with live K2.6 can be very slow. One pilot row showed `system_total_seconds=975.75` and `system_rewrite_seconds=947.994`. This is likely model-provider latency/retry behavior plus long rewrite prompts.

## 7.1 Evaluation Design

Recommended evaluation units:

- Input sample: original product copy from `eval_baseline_input.csv`.
- Candidate groups:
  - `original_sample`
  - system outputs: `system_preserve`, `system_conversion`, `system_style`
  - generic LLM outputs: `llm_preserve`, `llm_conversion`, `llm_style`
  - generic LLM single best: `llm_single_best`

Recommended blind-review metrics:

| Metric | Meaning |
| --- | --- |
| Selling point preservation | Whether original concrete claims/selling points are retained |
| Fact safety | Whether new unsupported facts, ingredients, functions, specs, or promises are introduced |
| Conversion strength | Whether copy improves purchase motivation |
| Style quality | Whether language is natural, polished, and suitable for the vertical |
| Variant differentiation | Whether three variants are meaningfully different |
| Overall preference | Which candidate a reviewer would choose for actual use |

Recommended scoring:

- 1 to 5 Likert score for each metric.
- Forced choice for final preference.
- Optional short reason field.

Suggested comparison levels:

- Variant-level: compare each candidate text independently.
- System-level: choose best among original/system/general LLM groups.
- Error-level: track hallucination, claim loss, generic wording, repetition, keyword stuffing.

## 7.2 Candidate Generation Command

Small pilot:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
.\.venv\Scripts\python.exe scripts\generate_eval_candidates.py `
  --output workspace_runtime_clean\reports\eval_candidates_pilot_next.csv `
  --max-total 4 `
  --max-per-vertical 1
```

Larger run after performance fixes:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
.\.venv\Scripts\python.exe scripts\generate_eval_candidates.py `
  --output workspace_runtime_clean\reports\eval_candidates_20x4.csv `
  --max-total 80 `
  --max-per-vertical 20 `
  --resume
```

Use `--resume` because generation is slow and should be restartable.

## 8. Suggested Next Work Order

1. Environment repair first.
   - The current ad hoc shell Python did not have `pandas`, although `requirements.txt` includes it.
   - Use `.venv\Scripts\python.exe` if the venv exists, or run dependency bootstrap before continuing.
   - Command: `pip install -r requirements.txt`

2. Confirm no long-running candidate process remains.
   - Check: `Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'generate_eval_candidates|03_build_kb|expand_jd' }`

3. Run a quick chain smoke test before changing code.
   - Use FastAPI `TestClient` or start backend and call `/health` and `/api/v1/optimize`.

4. Optimize rewrite latency before scaling evaluation.
   - Main bottleneck is `rewrite`.
   - Candidate actions:
     - Reduce `PROMPT_C` length.
     - Reduce retrieved quote payload.
     - Lower `max_tokens` if safe.
     - Add timeout and fallback specifically for `rewrite`.
     - Add cache around generic LLM baseline generation.
     - Consider a faster rewrite model or a two-step mode: instant default, thinking only for final high-quality mode.

5. Continue evaluation after latency is controlled.
   - Start with 4 to 8 samples.
   - Then expand to 20 per vertical only if throughput is acceptable.

## 8.1 Specific Rewrite Latency Work Items

Start here:

1. Inspect `PROMPT_C` in `core/llm_client.py`.
2. Reduce repeated instructions while preserving:
   - original selling point preservation
   - no unsupported ingredient/fact expansion
   - three distinct variants
   - JSON-only output
3. Clip `Top3_Quotes` and missing feature lists more aggressively in `rewrite_copy`.
4. Add stricter rewrite timeout:
   - `KIMI_REWRITE_TIMEOUT=60`
   - `KIMI_REWRITE_STRUCTURED_ATTEMPTS=1` or `2` for evaluation generation
5. Add an evaluation-mode option in `generate_eval_candidates.py`:
   - skip generic LLM baseline if already generated
   - cache generic baseline per sample
   - write per-step timing and current sample log after each stage
6. Consider temporary fallback:
   - If rewrite exceeds timeout, use `fallback_rewrite_copy` and mark `system_rewrite_source=fallback`.
   - This keeps evaluation table moving, but those rows must be tagged.

## 9. Useful Commands

Start everything:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
powershell -ExecutionPolicy Bypass -File scripts\start_all.ps1
```

Start backend only:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
powershell -ExecutionPolicy Bypass -File scripts\start_backend.ps1
```

Start frontend only:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
powershell -ExecutionPolicy Bypass -File scripts\start_frontend.ps1
```

Run eval baseline generation:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
python scripts\generate_eval_baseline.py --max-per-vertical 20
```

Run pilot candidate generation:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
python scripts\generate_eval_candidates.py --output workspace_runtime_clean\reports\eval_candidates_pilot_next.csv --max-total 4 --max-per-vertical 1
```

Rebuild Chroma:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
python scripts\rebuild_chroma_from_kb.py
```

Expand JD data:

```powershell
Set-Location D:\codex_project\Copywriting_optimizer
powershell -ExecutionPolicy Bypass -File scripts\expand_jd_verticals.ps1
```

## 10. Known Caveats

- Some older docs and helper scripts display mojibake in the current terminal, including `README.md`, `docs\CODEX_HANDOFF_CONTEXT.md`, and `scripts\create_handoff_bundle.py`. Prefer this handoff file as the starting context.
- The repo does not appear to be a Git worktree in this local directory. `git status` returned "not a git repository" in the previous session.
- The local environment used in this handoff check did not have `pandas`, despite `requirements.txt` listing it. Use the project venv or reinstall dependencies.
- Do not expose `.env`.
- The API key should not be embedded into docs, reports, generated bundles, or issue comments.
- `README.md`, `docs\CODEX_HANDOFF_CONTEXT.md`, and `scripts\create_handoff_bundle.py` show encoding corruption in this terminal. This new file is the preferred handoff source.
- This local directory did not behave as a Git repository in the previous session. If the next agent needs version control, first confirm whether a parent repo or separate source bundle exists.
- `__pycache__` files exist inside the source tree. They are runtime noise and should not be considered source.

## 11. Recommended First Prompt For The Next Agent

```text
This is the Copywriting Optimizer project at D:\codex_project\Copywriting_optimizer.
Start by reading docs\AGENT_HANDOFF_20260512.md, then inspect:
ad_copy_optimizer\api\main.py
ad_copy_optimizer\core\llm_client.py
ad_copy_optimizer\core\verticals.py
ad_copy_optimizer\core\selling_points.py
ad_copy_optimizer\core\vector_db.py
scripts\generate_eval_candidates.py

The current goal is to continue development from the Kimi 2.6 and evaluation-prep state.
First verify the local Python environment and run a small chain smoke test.
Then prioritize rewrite latency optimization before scaling evaluation candidate generation.
Do not include or print .env secrets.
```
