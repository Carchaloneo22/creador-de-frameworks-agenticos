#!/usr/bin/env python3
"""
package_framework.py — Bundle a project's agentic framework into a .plugin file.

A .plugin is a zip archive (renamed .plugin) containing the canonical
framework structure: plugin.json, README.md, skills/, agents/, hooks/, mcps.json,
and the CLAUDE.md/MEMORY.md as TEMPLATES (not the project-specific copies).

The script:
1. Validates the framework first (calls validate_framework.py).
2. Stages the bundle in /tmp/ to avoid mutating the project.
3. Excludes volatile / sensitive paths (sessions/, dreaming/runs/, .env, etc.).
4. Generates or refreshes plugin.json with the detected skills/agents.
5. Compresses into <name>.plugin.

Usage:
    python package_framework.py /path/to/project --output mi-framework.plugin
    python package_framework.py /path/to/project --output dist/mi.plugin --skip-validation
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent

# What we copy into the .plugin
INCLUDE_TOP_LEVEL = ["CLAUDE.md", "MEMORY.md"]
INCLUDE_CLAUDE_SUBDIRS = ["agents", "skills", "hooks"]
INCLUDE_CLAUDE_FILES = ["mcps.json"]

# What we explicitly REFUSE to include
EXCLUDE_PATTERNS = [
    re.compile(r"\.git(/|$)"),
    re.compile(r"node_modules"),
    re.compile(r"__pycache__"),
    re.compile(r"\.pytest_cache"),
    re.compile(r"\.venv"),
    re.compile(r"\.env(\.|$)"),  # .env, .env.local
    re.compile(r"\.claude/sessions"),
    re.compile(r"\.claude/dreaming/runs"),
    re.compile(r"\.claude/data/audit\.log"),
    re.compile(r"\.claude/data/pii-redactions\.log"),
    re.compile(r"\.DS_Store"),
]


def log(msg: str) -> None:
    print(f"[package] {msg}")


def should_exclude(rel_path: str) -> bool:
    """True if a path matches any excluded pattern."""
    for pattern in EXCLUDE_PATTERNS:
        if pattern.search(rel_path):
            return True
    return False


def run_validation(project: Path) -> int:
    """Run validate_framework.py inline. Returns its exit code."""
    validator = SCRIPT_DIR / "validate_framework.py"
    if not validator.exists():
        log(f"  ! validator not found at {validator}, skipping")
        return 0
    log("running validation...")
    result = subprocess.run(
        [sys.executable, str(validator), str(project)],
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result.returncode


def parse_frontmatter_name(content: str) -> str | None:
    m = re.match(r"---\s*\n(.*?)\n---", content, re.DOTALL)
    if not m:
        return None
    for line in m.group(1).splitlines():
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip()
    return None


def detect_skills_and_agents(claude_dir: Path) -> tuple[list[str], list[str]]:
    """Returns (skill_paths, agent_paths) relative to plugin root."""
    skills = []
    for skill_md in (claude_dir / "skills").glob("*/SKILL.md"):
        skills.append(f"skills/{skill_md.parent.name}")
    agents = []
    for agent_md in (claude_dir / "agents").glob("*.md"):
        agents.append(f"agents/{agent_md.name}")
    return skills, agents


def make_plugin_json(
    project: Path,
    staging: Path,
    name: str | None,
    version: str,
    description: str | None,
    author: str | None,
) -> dict:
    claude_dir = project / ".claude"
    skills, agents = detect_skills_and_agents(claude_dir)

    manifest_path = project / "plugin.json"
    manifest: dict = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            log("  ! existing plugin.json is malformed, regenerating from scratch")
            manifest = {}

    # Derive defaults
    derived_name = name or manifest.get("name") or project.name.lower().replace(" ", "-")
    derived_desc = description or manifest.get("description") or f"Agentic framework for {project.name}"

    manifest.update(
        {
            "name": derived_name,
            "version": version,
            "description": derived_desc,
            "skills": skills,
            "agents": agents,
        }
    )
    if author:
        manifest["author"] = author
    elif "author" not in manifest:
        manifest["author"] = os.environ.get("USER", "unknown")

    # Write into staging
    (staging / "plugin.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest


def stage_files(project: Path, staging: Path) -> int:
    """Copy the curated subset of project files into staging. Returns file count."""
    count = 0

    # Top-level files
    for name in INCLUDE_TOP_LEVEL:
        src = project / name
        if src.exists():
            shutil.copy2(src, staging / name)
            count += 1

    # .claude/<subdirs>
    claude_dir = project / ".claude"
    for sub in INCLUDE_CLAUDE_SUBDIRS:
        src_dir = claude_dir / sub
        if not src_dir.exists():
            continue
        dst_dir = staging / sub
        dst_dir.mkdir(exist_ok=True)
        for src_file in src_dir.rglob("*"):
            rel = src_file.relative_to(claude_dir)
            rel_str = str(rel).replace("\\", "/")
            if should_exclude(rel_str):
                continue
            if src_file.is_dir():
                (staging / rel).mkdir(parents=True, exist_ok=True)
            else:
                dest = staging / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dest)
                count += 1

    # .claude/<files>
    for name in INCLUDE_CLAUDE_FILES:
        src = claude_dir / name
        if src.exists():
            shutil.copy2(src, staging / name)
            count += 1

    # README from project if present, otherwise auto-generated
    readme_src = project / "README.md"
    readme_dst = staging / "README.md"
    if readme_src.exists():
        shutil.copy2(readme_src, readme_dst)
        count += 1
    else:
        readme_dst.write_text(
            f"# {project.name}\n\nAgentic framework packaged with "
            "Creador de Frameworks Agénticos.\n\n"
            "## Install\n\nUnzip into your project's `.claude/` directory.\n",
            encoding="utf-8",
        )
        count += 1

    return count


def compress(staging: Path, output: Path) -> None:
    """Zip the staging dir into the output .plugin file."""
    if output.exists():
        log(f"  ! overwriting existing {output}")
        output.unlink()
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in staging.rglob("*"):
            if path.is_file():
                zf.write(path, path.relative_to(staging))


def package(
    project: Path,
    output: Path,
    name: str | None,
    version: str,
    description: str | None,
    author: str | None,
    skip_validation: bool,
) -> int:
    project = project.resolve()
    output = output.resolve()

    if not (project / ".claude").is_dir():
        log(f"error: no .claude/ found in {project}")
        return 1

    if not skip_validation:
        rc = run_validation(project)
        if rc != 0:
            log("✗ validation found blockers. Fix them or pass --skip-validation.")
            return rc

    with tempfile.TemporaryDirectory(prefix="framework-pkg-") as tmp:
        staging = Path(tmp) / "plugin"
        staging.mkdir()
        log(f"staging at {staging}")
        count = stage_files(project, staging)
        log(f"staged {count} files")
        manifest = make_plugin_json(project, staging, name, version, description, author)
        log(f"manifest: {manifest['name']} v{manifest['version']} "
            f"({len(manifest['skills'])} skills, {len(manifest['agents'])} agents)")
        compress(staging, output)
        size_kb = output.stat().st_size / 1024
        log(f"✓ written {output} ({size_kb:.1f} KB)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Package a project framework into a .plugin file.")
    parser.add_argument("project_path", type=Path, help="Project root.")
    parser.add_argument("--output", type=Path, required=True, help="Output .plugin path.")
    parser.add_argument("--name", type=str, default=None, help="Plugin name (default: derived).")
    parser.add_argument("--version", type=str, default="0.1.0", help="Plugin version.")
    parser.add_argument("--description", type=str, default=None, help="Plugin description.")
    parser.add_argument("--author", type=str, default=None, help="Plugin author.")
    parser.add_argument("--skip-validation", action="store_true", help="Bypass validate_framework.py.")
    args = parser.parse_args()

    try:
        return package(
            project=args.project_path,
            output=args.output,
            name=args.name,
            version=args.version,
            description=args.description,
            author=args.author,
            skip_validation=args.skip_validation,
        )
    except Exception as exc:
        print(f"[package] error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
