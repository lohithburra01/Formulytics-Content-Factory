# SPEC — Formulytics Content Factory (decisions from grill session, 2026-11-15/16)

## Brand
- Name: **Formulytics** (spelling as in `formulyticsScript.py`). Instagram: https://www.instagram.com/formulytics/
- Logo: `assets/logo_black_bg.png` (white mark on black), `assets/logo_transparent.png` (white mark, transparent).
- Repo: user renames `Optimal-Lap` -> `formulytics-content-factory`. GitHub org umbrella: LATER, not now.
  Other repos get folded in later.

## Real numbers (user-provided)
- ~50K followers across Instagram + Facebook combined.
- Typically ~1M views per video; top video ~10M views.
- Followers include drivers from F1 and other series (karting, bikes, NASCAR), broadcasters,
  F1/motorsport/sim-racing pages and sim racers; many DM asking about the process
  (the origin of making this a showcase).

## Story / headline
"Agentic content factory": the agent starts from a goal (data can be fun -> viral content),
researches data sources, invents original formats, then builds a **semi-deterministic toolkit per
format** (physics, delta engine, render style) that gives the page structure and a consistent look.
Every race weekend it fills that toolkit with live data + fresh research, connects the dots and
produces the content. Two quality axes: engineering accuracy of the data, and engagement (hooks).
Input data is low-quality: map-matched, low-rate public timing feed.

## Formats in this repo (exactly these)
1. **Optimal lap**: per race weekend, from a track SVG.
2. **Era comparison**: optimal lap vs a different-era car on the same track (e.g. 2017 vs 2026, 2025 vs 2026, legend pole vs 2026).
3. **Driver lap comparison**: the delta engine (`LAP COMPARISON/hifi_delta_v2.py`, never delta_engine_v2.py).
4. **WIP: airflow / CFD sim** (separate repo D:/f1_hot_lap/airflow_sim_on_track), marked work in progress.

## Proof of accuracy
- `assets/ghostcar_validation.mp4`: side-by-side of the delta-engine reconstruction vs F1's official
  "ghost car" footage; car positions match. Compress for README (<10 MB mp4 + GIF in docs/media/).
- Pre-FP1 predictions vs real qualifying (scoreboard from memory files, e.g. Mexico sim +0.24 s vs real Q,
  pattern predictor 0.44 s vs physics 1.31 s blind LOO).

## Harness (must be REAL code that has run, not just a diagram)
- Runtime: **LangChain Deep Agents** (https://github.com/langchain-ai/deepagents, `pip install deepagents`),
  "the batteries-included agent harness".
- Models via **OpenRouter**: **DeepSeek V4 Pro** (orchestrator/critic) + **DeepSeek V4 Flash** (sub-agents).
  Verify exact OpenRouter ids. Hard budget cap ~$10.
- Orchestrator + sub-agents: research, format/calibration, simulation, critic.
- Tools = existing scripts wrapped (sim, raceline optimiser, delta engine, renderer).
- Gates = user's feedback memories as automated checks (line touches apexes, real traces only,
  zoom 28, dual-video style rules, no API x/y positions, etc.).
- Memory store, context management, tracing/observability (LangSmith), evals scored vs real data,
  cost tracking. User wants "as many agentic components as possible", chosen from their
  **JD keyword list (pending)**.
- Demo: end-to-end replay of **Sao Paulo 2026** (shipped sim 1:10.772; real Q known) scoring itself.

## Wording agreed / constraints
- Human role: user designed the harness and seeded early feedback; the agent turns that feedback into
  its own gates; user only touches it rarely at taste level. No per-weekend review described.
- Distribution: "outputs land in a `publish/` queue with caption + tags; distribution runs outside
  this repo." Do not describe an n8n/webhook integration as existing.
- Old README (Formula Dream / Formula Neon) is replaced completely.

## Approved architecture (maps jd_coverage_analysis.md checklist 1-9)
1. Multi-agent/skills/MCP: Deep Agents orchestrator + sub-agents researcher, format-designer/calibrator,
   simulator, critic, packager; one SKILL.md per format; FastMCP server exposing sim/optimiser/delta/render tools (scoped).
2. Evals: golden dataset = shipped weekends (real Q times + speed traces); deterministic metrics (lap-time error,
   speed-trace corr, gate pass rate); LLM-as-judge (hooks/captions, rule compliance); regression run in CI;
   LangSmith experiments + static HTML report in repo.
3. RAG: pgvector (docker) over research notes, regs, calibration logs, papers; cited answers; validator withholds unsupported claims.
4. Memory: episodic (per-weekend run logs), semantic (track knowledge graph), procedural (feedback -> gates), compaction; memory recall eval.
5. Observability/cost: LangSmith traces, cost+latency per step, budget cap, Pro/Flash routing with fallbacks, prompt caching.
6. Guardrails: fail-closed gates, audit ledger (JSONL), optional taste-approval interrupt (Deep Agents interrupt_on).
7. Production: FastAPI POST /runs, docker-compose, GitHub Actions CI, pytest, versioned per-video manifest.
8. Multi-provider via OpenRouter (one config line); README model comparison table.
9. Vertical demo: Sao Paulo 2026 replay.
Skipped: voice, TypeScript, k8s, canary.

## Build order / cut rule
core harness+tools+gates -> Sao Paulo run -> evals -> observability -> FastAPI/Docker/CI -> RAG -> graph memory.
Anything unfinished goes under README "Roadmap", never described as built.
