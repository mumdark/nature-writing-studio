# Changelog

## v2.0.2 validation alignment

- Local validation now reads the resource inventory, knowledge row counts and skill version from agents/openai.yaml, matching the v2.0.1 validator design.
- SKILL.md frontmatter and references/skill-config.yaml remain plain-text runtime inputs and are not parsed as YAML by the validator.


## v2.0.2

- Current release label normalized to `2.0.2`.
- Bundles all v2.0.1 writing prompts and native output templates with only resource paths relocated. The original orchestrator hands `sections[] + meta` to the outer Agent for stitching.
- Selects output only at the installed entry after the native workflow: `text` (default), `text_compact` or `full`. `full` passes through the complete native result, including any independent `meta` block. No standalone `summary` mode or rendering script.
- Uses a documented Agent-led upstream sync workflow, following the nature-plot-studio approach at the start of each writing request. It checks commit IDs, verifies writing resources, caches complete snapshots and falls back without replacing the installed directory or running a background updater.
- Accepts both the original `prompts/knowledge` layout and the current `references/prompts` and `references/knowledge` layout; upstream snapshots do not need the local resource manifest or a fixed selector script.
- Keeps `PyYAML` in `requirements.txt` for optional local maintenance validation, documents macOS virtual-environment setup, and gives an actionable installation message when it is missing. Writing and Agent-led sync do not require it.
- Earlier `v2.1.x` through `v2.3.x` entries below are retained as development history for traceability; they do not describe the current sync or response-rendering workflow.

## v2.3.4

- Added matching Markdown headings to the individual `text`, `text_compact` and `summary` outputs.
- Kept `full` as the three Markdown blocks in the same order; explicit JSON serialization remains available.

## v2.3.3

- Changed default `full` rendering to three Markdown blocks: `text`, `text_compact` and `summary`.
- Defined `summary` as a Markdown metadata list; `text` and `text_compact` remained prose-only outputs in this version.
- Kept structured intermediate records and explicit JSON serialization via `--json`. Assembly remains the outer agent's responsibility.

## v2.3.2

- Moved all multi-section stitching and cross-section transition handling back to the outer agent.
- Reduced `scripts/format_output.py` to selecting `full|text|text_compact|summary` from finalized fields only.
- Defined multi-section `full` as stitched full prose, stitched compact prose, and a summary containing manuscript metadata, section summaries, cross-section audit and degradation flags.

## v2.3.1

- Restored the original multi-section failure policy: skip null prose during stitching while retaining failed-section summaries and degradation flags.
- Restored outer-agent responsibility for cross-section transitions. An optional internal `--transitions` sidecar lets the formatter include variant-specific bridges before selecting the public output.
- Restored `meta.*` paths throughout orchestration; the outer finalizer maps manuscript metadata into public `summary`.
- Kept the four public output modes `full|text|text_compact|summary` and default `text`.

## v2.3.0

- Changed multi-section orchestration to return unstitched `sections[] + meta`; the outer agent now stitches section prose before applying the shared `full|text|text_compact|summary` selector.
- Extended `scripts/format_output.py` to finalize raw multi-section results, preserving ordered section summaries and manuscript-level metadata in `summary`.

## v2.2.0

- Renamed the complete three-field output mode from `all` to `full` across the skill instructions, prompts, configuration, documentation and CLI.
- The retired `all` output value is rejected; the default remains `text`.

## v2.1.0

- Added a per-request upstream selector that resolves the GitHub `main` commit, caches complete snapshots by commit, validates each candidate against the skill resource manifest, and falls back to the last complete snapshot or bundled skill. It does not replace the installed skill or run as a background service.
- Added the shared `output=all|text|text_compact|summary` interface. The default returns only `text`; `multi_section` validates and stitches prose before applying the same selector.
- Added offline and pinned-snapshot selection, bounded timeouts, safe archive extraction, and focused selector/output tests.

## Layout update (2026-12-10)

- Made the repository root the installable skill root, with `SKILL.md`, `agents/`, `scripts/`, `references/` and `tests/` alongside the bilingual READMEs.
- Moved prompts and all knowledge resources into `references/prompts/` and `references/knowledge/`. TSV contents and the writing fixture are unchanged.
- Kept Agent writing configuration in `references/skill-config.yaml`. The local validator uses `agents/openai.yaml` for metadata and resource validation.
- Moved the writing fixture to `tests/fixtures/zh_splicing.txt` and the roadmap and changelog into `references/`.
- Updated resource paths, installation examples and validation commands. The validator now checks every target prompt and all 13 TSV row counts.
- Kept supported skill frontmatter fields and placed the existing version in `metadata.version`. Writing procedures remain in the skill body and supporting prompts.

Earlier entries describe historical layouts and external build or release workspaces.

## v2.0.1+v3.1-active (2026-08-25)

The active development line. Working copy: nature-writing-studio_v2.0.1/.
Install path: C:\Users\30768\.codex\skills\nature-writing-studio\.
Frozen release snapshot: release/nature-writing-studio_v2.0.1-active_2026-08-25/.

### Added since v2.0.0

#### v3 layer (knowledge base, deterministic TSVs distilled by MiniMax-M3 from 412 Nature papers)

- references/knowledge/gap_transitions.tsv (1668 rows) - within-section pivot-word templates indexed by (section, pivot_word).
- references/knowledge/opener_distribution.tsv (10488 rows) - section-scoped 3-gram openers. Top finding: here we opens 279/412 abstracts.
- references/knowledge/cross_section_linkers.tsv (1670 rows) - first-sentence cross-section bridge patterns. Top: Having established X, we next asked whether Y (intro->results, 50 papers).
- references/knowledge/hedge_verbs.tsv (124 rows) - causal / associative / speculative verb-tier priors. suggest 1645/409, show 1379/401.
- references/knowledge/results_discussion_openers.tsv (4864 rows) - results/discussion first-sentence templates.

Validation: 18/18 spot-check pass (LCS ratio >= 0.5).

#### v3.1 proto seed (added 2026-08-25)

- references/knowledge/inter_section_argue_chains.tsv (21 rows, v3.1 proto) - 3-step argumentative chain (claim_verb, evidence_verb, hedge_verb, tier) derived from existing v3 TSVs (not a fresh 412-paper LLM observation pass). Some claim_verb=y rows are honest placeholders. See references/roadmap-v3.md for the full-distillation plan.

#### Tooling

- scripts/run_e2e_sanity.py (6KB) - CLI with three subcommands:
  - validate: checks openai.yaml routing + TSV row counts against knowledge_summary.
  - inspect <fixture.txt>: lists per-section TSV candidates the section prompt would load.
  - probe: top-5 rows of every v3 TSV.
- tests/fixtures/zh_splicing.txt - a real Chinese abstract fixture for end-to-end demo.
- distillation/v3/ - infrastructure for a full Direction A distillation:
  - data/selected_20.txt - 20 highest-raw_chars papers with all four sections present.
  - scripts/slice_sections.py / slice_bridges.py - mechanical section slicing (not AI extraction).
  - data/slices/*.slice.txt - 20 sliced papers (head/tail per section).
  - data/bridges.tsv - 40 bridge records.

#### Documentation

- references/roadmap-v3.md (7KB) - three proposed v3 directions + status table.

### Fixed (caught by sanity tool, 2026-08-25)

- skill/agents/openai.yaml:
  - required_files was missing the skill/ prefix on SKILL.md -> now skill/SKILL.md.
  - knowledge_summary.anti_ai_patterns.rows was 135, actual file has 136 data rows -> corrected to 136.
  - knowledge_summary.v3_deterministic block added.
  - distillation_provenance.v3_layer block added.
  - inter_section_argue_chains.tsv added to required_files as v3.1 proto.

### Verification

- python scripts/run_e2e_sanity.py validate -> PASS - v2.0.1 routing intact, all TSV counts match knowledge_summary.
- All 5 v3 TSVs + openai.yaml SHA256 match between working copy and ~/.codex/skills/nature-writing-studio/.

## v2.0.0 (2026-07-27)

Release snapshot at release/nature-writing-studio_v2.0.0-release_2026-07-27_21-03/.

- Refactored agents/openai.yaml as single source of truth.
- Same 5 hand-curated TSVs (writing_rules / phrase_bank / anti_ai_patterns / domain_register / paper_story_patterns).
- Added multi_section.txt orchestrator.

## v1.x (legacy, 2026-07-06 - 2026-08-13)

Superseded. Frozen at release/nature-writing_v1.x-legacy_2026-08-25/.
ARCHIVED.md in that directory explains why and points to the v2 line.
