#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate a nature-writing-studio skill root and inspect its local corpus."""
from __future__ import annotations
import argparse, re, sys
from pathlib import Path

from dependencies import DependencyError, require_pyyaml

try:
    yaml = require_pyyaml()
except DependencyError as exc:
    print(str(exc), file=sys.stderr)
    raise SystemExit(2)

DEFAULT_SKILL_ROOT = Path(__file__).resolve().parent.parent
SKILL_ROOT = DEFAULT_SKILL_ROOT
OPENAI_YAML = SKILL_ROOT / "agents" / "openai.yaml"
KNOWLEDGE = SKILL_ROOT / "references" / "knowledge"

V3_TSVS = ["gap_transitions.tsv","opener_distribution.tsv","cross_section_linkers.tsv","hedge_verbs.tsv","results_discussion_openers.tsv"]
ALLOWED_OUTPUT_MODES = {"text", "text_compact", "full"}
CORE_TSVS = [
    "writing_rules.tsv", "phrase_bank.tsv", "anti_ai_patterns.tsv",
    "domain_register.tsv", "paper_story_patterns.tsv", "cross_section_rules.tsv",
    "sentence_stats_by_domain.tsv", "inter_section_argue_chains.tsv", *V3_TSVS,
]

TSV_SNIPPET_COL = {
    "gap_transitions.tsv": "template",
    "opener_distribution.tsv": "opener_3gram",
    "cross_section_linkers.tsv": "pattern",
    "hedge_verbs.tsv": "verb",
    "results_discussion_openers.tsv": "opener_template",
}

SECTION_TSV_MAP = {
    "abstract": [
        ("gap_transitions.tsv","section","abstract"),
        ("opener_distribution.tsv","section","abstract"),
        ("hedge_verbs.tsv","tier",None),
    ],
    "introduction": [
        ("gap_transitions.tsv","section","introduction"),
        ("opener_distribution.tsv","section","introduction"),
        ("cross_section_linkers.tsv","from_section","introduction"),
    ],
    "methods": [("opener_distribution.tsv","section","methods")],
    "results": [
        ("opener_distribution.tsv","section","results"),
        ("results_discussion_openers.tsv","section","results"),
        ("hedge_verbs.tsv","tier",None),
    ],
    "discussion": [
        ("gap_transitions.tsv","section","discussion"),
        ("opener_distribution.tsv","section","discussion"),
        ("cross_section_linkers.tsv","from_section","discussion"),
        ("results_discussion_openers.tsv","section","discussion"),
    ],
    "figure_legend": [("opener_distribution.tsv","section","figure_legend")],
    "sentence": [],
}

def read_tsv(path):
    text = path.read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return [], []
    header = lines[0].split("\t")
    rows = []
    for ln in lines[1:]:
        cells = ln.split("\t")
        rows.append({h: (cells[i] if i < len(cells) else "") for i, h in enumerate(header)})
    return header, rows

def load_validator_config():
    return yaml.safe_load(OPENAI_YAML.read_text(encoding="utf-8"))

def cmd_validate(_):
    cfg = load_validator_config()
    fails = []
    if cfg.get("name") != "nature-writing-studio":
        fails.append("agents/openai.yaml name must be nature-writing-studio")
    if not isinstance(cfg.get("version"), str) or not cfg["version"].strip():
        fails.append("agents/openai.yaml version must be a non-empty string")
    skill_entry = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    selector, _, native = skill_entry.partition("## What this skill does")
    public_modes = re.findall(r"^- `output=(\w+)`", selector, flags=re.MULTILINE)
    if len(public_modes) != 3 or set(public_modes) != ALLOWED_OUTPUT_MODES or "default: `text`" not in selector:
        fails.append("SKILL.md must expose only text (default), text_compact, full")
    if not all(step in native for step in ("## Operating procedure", "## Output contract", "## meta", "## text vs text_compact")):
        fails.append("SKILL.md must retain the native workflow and output examples")
    if "references/upstream-sync.md" not in selector:
        fails.append("SKILL.md must select resources before writing")
    if "](references/skill-config.yaml)" not in selector or "`constraints`" not in selector:
        fails.append("SKILL.md must link the installed writing constraints before the native workflow")
    prompts = SKILL_ROOT / "references/prompts"
    for path in prompts.rglob("*.txt"):
        content = path.read_text(encoding="utf-8")
        if re.search(r"\boutput\s*=", content) or "format_output.py" in content:
            fails.append(f"public selection must stay outside native prompts: {path.name}")
    writer = (prompts / "system_writer.txt").read_text(encoding="utf-8")
    if not all(item in writer for item in ("## Output Contract", '"text"', '"text_compact"', '"summary"', '"untraceable_tokens"')):
        fails.append("missing native writer output contract")
    sync = cfg.get("upstream_sync", {})
    if sync.get("method") != "agent_documented_workflow":
        fails.append("upstream_sync.method must be agent_documented_workflow")
    if "selector" in sync:
        fails.append("upstream_sync must not require a selector script")
    sync_doc = (SKILL_ROOT / "references" / "upstream-sync.md").read_text(encoding="utf-8")
    for required_instruction in (
        "before planning the writing request",
        "GitHub or Git tool",
        "snapshots/<commit>",
        "last complete active snapshot",
        "three-mode output contract",
    ):
        if required_instruction not in sync_doc:
            fails.append(f"upstream-sync.md is missing required agent workflow instruction: {required_instruction}")
    if "scripts/select_snapshot.py" in skill_entry:
        fails.append("SKILL.md must route upstream checks through the documented agent workflow")
    if "format_output.py" in skill_entry or "format_output.py" in sync_doc:
        fails.append("the installed entry and upstream workflow must use direct Agent output")
    interface = cfg.get("interface", {})
    for key in ("display_name", "short_description", "default_prompt"):
        if not isinstance(interface.get(key), str) or not interface[key].strip():
            fails.append(f"agents/openai.yaml interface.{key} is missing or empty")
    if f"${cfg['name']}" not in interface.get("default_prompt", ""):
        fails.append("agents/openai.yaml default_prompt does not reference the skill")
    required_files = cfg.get("required_files", [])
    if not isinstance(required_files, list) or not required_files:
        fails.append("agents/openai.yaml required_files must be a non-empty list")
        required_files = []
    for rel in dict.fromkeys(required_files):
        sections = (*SECTION_TSV_MAP, "multi_section") if "<target>" in rel else ("",)
        for section in sections:
            rel_path = rel.replace("<target>", section)
            target = (SKILL_ROOT / rel_path).resolve()
            try:
                target.relative_to(SKILL_ROOT)
            except ValueError:
                fails.append(f"resource path is outside the skill root: {rel_path}")
                continue
            if not target.is_file():
                fails.append(f"missing required_file: {rel_path}")
            elif not target.stat().st_size:
                fails.append(f"empty required_file: {rel_path}")
    for section in (*SECTION_TSV_MAP, "multi_section"):
        prompt = SKILL_ROOT / "references" / "prompts" / "sections" / f"{section}.txt"
        if prompt.is_file():
            content = prompt.read_text(encoding="utf-8")
            body, _, template = content.partition("## Output format")
            if not body.strip() or not template.strip():
                fails.append(f"missing writing guidance or native output template: {section}")
            fields = ('"original"', '"text"', '"text_compact"', '"summary"') if section == "sentence" else ("## text\n", "## text_compact\n", "## summary\n")
            if not all(field in template for field in fields):
                fails.append(f"incomplete native output template: {section}")
            if section == "multi_section":
                for required in ('"sections": [', '"meta": {', '"cross_section":', '"degraded":',
                                 "**Do not stitch prose**", "skip null sections during stitching",
                                 "transitions are the agent's responsibility during stitching"):
                    if required not in body:
                        fails.append(f"missing native multi-section instruction: {required}")
    summary = cfg.get("knowledge_summary", {})
    declared_tables = set()
    for group in (summary, summary.get("v3_deterministic", {})):
        for key, val in group.items():
            if not isinstance(val, dict) or "rows" not in val:
                continue
            if not re.fullmatch(r"[a-z0-9_]+", key):
                fails.append(f"invalid knowledge_summary table name: {key}")
                continue
            declared_tables.add(f"{key}.tsv")
            tsv_path = KNOWLEDGE / f"{key}.tsv"
            if not tsv_path.exists():
                fails.append(f"knowledge_summary key '{key}' references missing TSV")
                continue
            _, rows = read_tsv(tsv_path)
            if len(rows) != val["rows"]:
                fails.append(f"row count mismatch: {key}.tsv summary={val['rows']} actual={len(rows)}")
    for name in sorted(set(CORE_TSVS) - declared_tables):
        fails.append(f"knowledge_summary is missing a row count for {name}")
    if "v3_deterministic" not in summary:
        fails.append("knowledge_summary.v3_deterministic block missing")
    if "v3_layer" not in cfg.get("distillation_provenance", {}):
        fails.append("distillation_provenance.v3_layer block missing")
    for tsv in V3_TSVS:
        p = KNOWLEDGE / tsv
        if not p.exists():
            fails.append(f"v3 TSV missing: {tsv}")
            continue
        _, rows = read_tsv(p)
        if not rows:
            fails.append(f"v3 TSV empty: {tsv}")
    if fails:
        print("FAIL")
        for f in fails:
            print(f"  - {f}")
        return 1
    print(f"PASS - v{cfg['version']} skill routing intact, all TSV counts match agents/openai.yaml.")
    return 0

def cmd_inspect(args):
    fixture = Path(args.fixture)
    if not fixture.is_absolute():
        fixture = SKILL_ROOT / fixture
    if not fixture.exists():
        print(f"fixture not found: {fixture}", file=sys.stderr)
        return 1
    text = fixture.read_text(encoding="utf-8")
    print(f"Fixture: {fixture}")
    print(f"Length:  {len(text)} chars, {len(text.split())} whitespace tokens")
    print(f"First 80 chars: {text[:80].strip()!r}")
    print()
    for section, tsv_specs in SECTION_TSV_MAP.items():
        if not tsv_specs:
            print(f"[{section}] (no v3 TSV prior)")
            continue
        print(f"[{section}]")
        for tsv_name, col, want in tsv_specs:
            _, rows = read_tsv(KNOWLEDGE / tsv_name)
            hits = rows if want is None else [r for r in rows if r.get(col) == want]
            snip = TSV_SNIPPET_COL.get(tsv_name, "")
            print(f"  {tsv_name:36s} filter={col}={want!s:14s} -> {len(hits):5d} candidate rows")
            for r in hits[:2]:
                snippet = (r.get(snip) or "").replace("\t"," ")[:90]
                print(f"      - {snippet}")
        print()
    return 0

def cmd_probe(_):
    for tsv in V3_TSVS:
        path = KNOWLEDGE / tsv
        header, rows = read_tsv(path)
        print(f"==== {tsv} ({len(rows)} rows) ====")
        print(f"  cols: {header}")
        for r in rows[:5]:
            show = {k: ((v[:80]+"...") if len(v)>80 else v) for k,v in r.items()}
            print(f"  {show}")
        print()
    return 0

def main():
    p = argparse.ArgumentParser(description="nature-writing-studio resource validator and corpus inspector")
    p.add_argument("--skill-root", type=Path, default=DEFAULT_SKILL_ROOT,
                   help="skill snapshot root containing SKILL.md")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="check UI metadata, all section routes, and agents/openai.yaml TSV counts")
    pi = sub.add_parser("inspect", help="list per-section TSV priors for a fixture")
    pi.add_argument("fixture", help="path to a Chinese or English draft fixture")
    sub.add_parser("probe", help="top-5 rows of every v3 TSV")
    args = p.parse_args()
    global SKILL_ROOT, OPENAI_YAML, KNOWLEDGE
    SKILL_ROOT = args.skill_root.resolve()
    OPENAI_YAML = SKILL_ROOT / "agents" / "openai.yaml"
    KNOWLEDGE = SKILL_ROOT / "references" / "knowledge"
    try:
        return {"validate": cmd_validate, "inspect": cmd_inspect, "probe": cmd_probe}[args.cmd](args)
    except (OSError, ValueError, TypeError, AttributeError, yaml.YAMLError) as exc:
        print(f"FAIL - could not read skill resources: {exc}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
