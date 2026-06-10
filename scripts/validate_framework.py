#!/usr/bin/env python3
"""
validate_framework.py — Verify the structure and consistency of a project's
agentic framework.

Runs Layer 1 (deterministic) and Layer 2 (state assertions) of the
Swiss Cheese evaluation model (see references/swiss-cheese.md).

Layer 3 (LLM-as-judge) is delegated to the framework-reviewer subagent and
not implemented here.

Usage:
    python validate_framework.py /path/to/project
    python validate_framework.py /path/to/project --json > report.json

Exit code:
    0 — all checks passed (no blockers)
    1 — blockers found
    2 — script error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List


# --- Configuration ---

REQUIRED_FILES = ["CLAUDE.md", "MEMORY.md"]
REQUIRED_CLAUDE_DIRS = [
    ".claude/agents",
    ".claude/skills",
    ".claude/sessions",
    ".claude/dreaming",
    ".claude/data",
]
CLAUDE_MD_REQUIRED_SECTIONS = [
    "Contexto del proyecto",
    "Estándares técnicos",
    "Reglas inviolables",
    "Estructura del repo",
    "Workflows comunes",
    "Definiciones de éxito",
]
SECRET_PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "OpenAI/Anthropic-style API key"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key"),
    (re.compile(r"BEGIN (?:RSA )?PRIVATE KEY"), "PEM private key"),
    (re.compile(r"(?i)\bpassword\s*=\s*['\"][^'\"]{4,}['\"]"), "Hardcoded password"),
    (re.compile(r"(?i)\bapi_?key\s*=\s*['\"][^'\"]{8,}['\"]"), "Hardcoded api_key"),
]
PLACEHOLDER_PATTERNS = [
    re.compile(r"\bTODO\b"),
    re.compile(r"\bFIXME\b"),
    re.compile(r"<PLACEHOLDER>"),
    re.compile(r"<RELLENAR>"),
]
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)


# --- Result types ---

SEVERITIES = ("blocker", "major", "minor", "nit")


@dataclass
class Finding:
    layer: int
    severity: str  # blocker | major | minor | nit
    check: str
    detail: str
    path: str = ""


@dataclass
class Report:
    project_path: str
    findings: List[Finding] = field(default_factory=list)

    def add(self, layer: int, severity: str, check: str, detail: str, path: str = "") -> None:
        assert severity in SEVERITIES
        self.findings.append(Finding(layer, severity, check, detail, path))

    @property
    def blocker_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "blocker")

    def to_dict(self) -> dict:
        return {
            "project_path": self.project_path,
            "summary": {
                "total": len(self.findings),
                **{sev: sum(1 for f in self.findings if f.severity == sev) for sev in SEVERITIES},
            },
            "findings": [asdict(f) for f in self.findings],
        }


# --- Helpers ---


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except Exception:
        return ""


def parse_frontmatter(content: str) -> dict | None:
    m = FRONTMATTER_RE.match(content)
    if not m:
        return None
    block = m.group(1)
    # Very small YAML-ish parser — we only care about top-level key: value.
    fm: dict[str, str] = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


# --- Layer 1: deterministic ---


def layer1(project: Path, report: Report) -> None:
    # Required root files
    for name in REQUIRED_FILES:
        p = project / name
        if not p.exists():
            report.add(1, "blocker", "required_file", f"Missing {name}", str(p))
        elif p.stat().st_size == 0:
            report.add(1, "blocker", "non_empty_file", f"{name} is empty", str(p))

    # .claude/ tree
    for sub in REQUIRED_CLAUDE_DIRS:
        if not (project / sub).is_dir():
            report.add(1, "blocker", "required_dir", f"Missing {sub}/", str(project / sub))

    # CLAUDE.md sections
    claude_md = project / "CLAUDE.md"
    if claude_md.exists():
        content = read(claude_md)
        for section in CLAUDE_MD_REQUIRED_SECTIONS:
            if section not in content:
                report.add(
                    1,
                    "major",
                    "claude_md_section",
                    f"CLAUDE.md is missing required section: '{section}'",
                    str(claude_md),
                )

    # Agents — frontmatter present
    for agent in (project / ".claude/agents").glob("*.md"):
        fm = parse_frontmatter(read(agent))
        if fm is None:
            report.add(1, "blocker", "agent_frontmatter", "No frontmatter block", str(agent))
            continue
        if "name" not in fm or not fm.get("name"):
            report.add(1, "blocker", "agent_name", "Agent missing `name` in frontmatter", str(agent))
        if "description" not in fm or not fm.get("description"):
            report.add(1, "blocker", "agent_description", "Agent missing `description`", str(agent))

    # Skills — frontmatter present
    for skill_md in (project / ".claude/skills").glob("*/SKILL.md"):
        fm = parse_frontmatter(read(skill_md))
        if fm is None:
            report.add(1, "blocker", "skill_frontmatter", "No frontmatter block", str(skill_md))
            continue
        if "name" not in fm:
            report.add(1, "blocker", "skill_name", "Skill missing `name`", str(skill_md))
        if "description" not in fm:
            report.add(1, "blocker", "skill_description", "Skill missing `description`", str(skill_md))

    # JSON files parseable
    for json_path in list((project / ".claude/hooks").glob("*.json")) + (
        [project / ".claude/mcps.json"] if (project / ".claude/mcps.json").exists() else []
    ):
        try:
            json.loads(read(json_path))
        except Exception as exc:
            report.add(1, "blocker", "json_parse", f"Invalid JSON: {exc}", str(json_path))


# --- Layer 2: state assertions ---


def layer2(project: Path, report: Report) -> None:
    # Secrets in critical files
    critical_files = list(project.rglob("CLAUDE.md")) + list(project.rglob("MEMORY.md"))
    critical_files += list((project / ".claude").rglob("*.md"))
    critical_files += list((project / ".claude").rglob("*.json"))
    for f in critical_files:
        if not f.is_file():
            continue
        content = read(f)
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(content):
                report.add(2, "blocker", "secret_leak", f"Possible secret ({label})", str(f))

    # Placeholders left hanging
    placeholder_targets = [
        project / "CLAUDE.md",
        project / "MEMORY.md",
    ] + list((project / ".claude/agents").glob("*.md")) + list(
        (project / ".claude/skills").glob("*/SKILL.md")
    )
    for f in placeholder_targets:
        if not f.is_file():
            continue
        content = read(f)
        for pat in PLACEHOLDER_PATTERNS:
            if pat.search(content):
                report.add(
                    2,
                    "minor",
                    "placeholder",
                    f"Placeholder/TODO left in file: {pat.pattern}",
                    str(f),
                )

    # CLAUDE.md size
    cm = project / "CLAUDE.md"
    if cm.exists():
        line_count = read(cm).count("\n") + 1
        if line_count > 250:
            report.add(
                2,
                "major",
                "claude_md_size",
                f"CLAUDE.md has {line_count} lines (>250). Move detail to skills or references.",
                str(cm),
            )

    # SKILL.md size
    for skill_md in (project / ".claude/skills").glob("*/SKILL.md"):
        line_count = read(skill_md).count("\n") + 1
        if line_count > 500:
            report.add(
                2,
                "major",
                "skill_md_size",
                f"{skill_md.parent.name}/SKILL.md has {line_count} lines (>500). Move detail to references/.",
                str(skill_md),
            )

    # mcps.json should reference env vars, not literal credentials
    mcps = project / ".claude/mcps.json"
    if mcps.exists():
        content = read(mcps)
        # If a value looks like `"<HEX_OR_TOKEN>"` it's suspicious.
        if re.search(r'"(?:token|key|secret|password)"\s*:\s*"[^${}][^"]{8,}"', content, re.IGNORECASE):
            report.add(
                2,
                "blocker",
                "mcps_hardcoded_credential",
                "mcps.json appears to contain a hardcoded credential. Use ${ENV_VAR} instead.",
                str(mcps),
            )


# --- Runner ---


def validate(project: Path) -> Report:
    report = Report(project_path=str(project))
    layer1(project, report)
    layer2(project, report)
    return report


def print_report(report: Report) -> None:
    summary = report.to_dict()["summary"]
    print(f"Validation report for: {report.project_path}")
    print(
        f"  total={summary['total']}  blockers={summary['blocker']}  "
        f"majors={summary['major']}  minors={summary['minor']}  nits={summary['nit']}"
    )
    print()
    if not report.findings:
        print("  ✓ No issues found.")
        return
    by_severity = {sev: [f for f in report.findings if f.severity == sev] for sev in SEVERITIES}
    for sev in SEVERITIES:
        items = by_severity[sev]
        if not items:
            continue
        print(f"--- {sev.upper()} ({len(items)}) ---")
        for f in items:
            location = f" [{f.path}]" if f.path else ""
            print(f"  • L{f.layer} {f.check}{location}")
            print(f"      {f.detail}")
        print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the structure of a project's agentic framework.")
    parser.add_argument("project_path", type=Path, help="Path to the project root.")
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    args = parser.parse_args()

    if not args.project_path.is_dir():
        print(f"error: not a directory: {args.project_path}", file=sys.stderr)
        return 2

    report = validate(args.project_path.resolve())

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print_report(report)

    return 1 if report.blocker_count > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
