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

