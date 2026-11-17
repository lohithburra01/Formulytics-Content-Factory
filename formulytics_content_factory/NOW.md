# NOW — Formulytics showcase repo (resume state)

Read this first. Do NOT replay chat history. Latest state: 2026-11-17.

## Where the repo is
- Public: https://github.com/lohithburra01/Formulytics-Content-Factory
- Local working copy: `D:/f1_hot_lap_personal`, branch `factory`; push `factory` to origin `factory` AND `main`.
  Use `git -c safe.directory=*`. Never push the team repo (D:/f1_hot_lap).
- HEAD pushed: `e4f7d95a` (2026-11-17). CI (unit + engine regression) green as of 2026-11-16.
- Backup of pre-factory main: tag `backup/main-pre-factory-2026-11-16`.

## What the repo says (decided, don't re-litigate)
- **The FRAMEWORK is the product**: "Formulytics Retention Framework", a framework for agents to produce content that
  holds attention, every week, from raw data. Two parts: **Discover** (find + freeze a format, owner steers at
  2 checkpoints) and **Produce** (locked base + open slots, variant library, rulebook checked on a scene manifest
  before rendering, 3 s preview + vision judge, owner pick, score vs reality and retention, learn).
- Agentic/harness work is shown but NOT front and centre (that reads as a college showcase). No one-off run
  references (run ids, single-run cost, demo anecdotes) in the README.
- README order: Why · How it works (framework.svg) · Core concepts · The harness (harness.svg) · Use it for your own
  content · Reference deployment: Formulytics · Status · Quickstart · Repository.
- Audience: ~50K followers IG+FB, "videos regularly pass a million views", top reel 6.8 million.
  Best reels: optimal lap = Da5omZXRHuT, era = Dd96Pj0NA4T, driver quali comparison = DZQInymS2Ce.
- Owner's rulebook (retention/format "epiphanies") is PRIVATE: never quote or hint at any real rule, even chat
  examples. Repo ships schema + placeholder rules only; `*.private.yaml` gitignored.
- Style: diagrams are SVG in the Formulytics video look (black, white outlined cards, HUD colours = meaning:
  green tool, orange agent, yellow human, red gate). Edit `docs/diagrams/make_diagrams.py` and rerun it; never Mermaid.
  No trace screenshots, no Q&A headings, no AI-overview quotes. F1 font NOT embedded (licence).

## File map (showcase repo)
- `README.md` — front page (framework-first).
- `frameworks/SHARED.md` (core: script-vs-model line, evidence grades, honesty layers, autonomy, verified prior art
  §7), `DISCOVER.md`, `PRODUCE.md`, `templates/{rulebook,format,variant,source_card}.example.yaml`.
- `docs/HARNESS.md` (components, gates R1–R8, memory, cost, permissions), `docs/RESULTS.md` (season scoreboard,
  run guarantees, eval suite), `docs/diagrams/*.svg` + generator.
- `factory/` harness (Deep Agents orchestrator + researcher/simulator/critic/packager, gates, memory, RAG, evals,
  API, MCP). Known gap: `agents.py` names the optimal-lap format in the orchestrator prompt.

## Verified numbers (only use these)
Golden MAE 1.07 s all, 0.13 s since current method (Mexico +0.244, São Paulo +0.009 vs fastest dry lap; Q was wet).
Retrieval hit@4 0.83, off-topic 3/3 withheld, memory 6/6, 22 tests pass. Caption judge runs in evals only, not per run.

## Open / next (only if owner asks)
- Retention screenshots from owner → retention data for Produce's scoring.
- Build order if implementing: scene manifest export → rulebook checks → format grammar + variant library →
  designer agent + hooks → preview + vision judge → review-packet pick log → retention ingestion → V-JEPA 2 layer →
  decouple orchestrator from optimal-lap → second domain (cricket).
- Owner's objective so far: SHOW the design in the repo; don't run things unless asked.

## History (one line each)
- 2026-11-16: harness built, run, pushed; missed-weekend commits folded in (2b77cf6d).
- 2026-11-17: frameworks + README rewrite (3721ed64); framework-first README + brand diagrams (e4f7d95a).
