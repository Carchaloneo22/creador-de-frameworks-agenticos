#!/usr/bin/env python3
"""
scaffold_framework.py — Bootstrap the agentic framework of a project.

Creates the canonical .claude/ directory tree + CLAUDE.md + MEMORY.md
based on the templates of the Creador de Frameworks Agénticos plugin.

Usage:
    python scaffold_framework.py --project-path /path/to/project --project-name "My Project"

The script is idempotent: if .claude/ already exists, it only creates
what is missing. It NEVER overwrites a non-empty CLAUDE.md or MEMORY.md.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from textwrap import dedent


# --- Where this script lives (used to locate templates) ---
SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = PLUGIN_ROOT / "templates"


# --- Canonical .claude/ tree ---
CLAUDE_SUBDIRS = [
    ".claude/agents",
    ".claude/skills",
    ".claude/hooks",
    ".claude/sessions",
    ".claude/dreaming/runs",
    ".claude/dreaming/insights",
    ".claude/data/adrs",
    ".claude/data/runbooks",
]


def log(msg: str) -> None:
    print(f"[scaffold] {msg}")


def ensure_dir(path: Path) -> bool:
    """Create directory if missing. Returns True if created, False if already existed."""
    if path.exists():
        return False
    path.mkdir(parents=True, exist_ok=True)
    return True


def ensure_gitkeep(path: Path) -> None:
    """Drop a .gitkeep so empty directories are tracked."""
    gitkeep = path / ".gitkeep"
    if not gitkeep.exists() and not any(path.iterdir()):
        gitkeep.write_text("")


def copy_template(template_path: Path, dest: Path, project_name: str) -> bool:
    """
    Copy a template into dest, replacing <NOMBRE DEL PROYECTO>.
    Returns True if written, False if dest already existed with content.
    """
    if dest.exists() and dest.stat().st_size > 0:
        log(f"  → skip (already populated): {dest.name}")
        return False
    if not template_path.exists():
        log(f"  ✗ template missing: {template_path}")
        return False
    content = template_path.read_text(encoding="utf-8")
    content = content.replace("<NOMBRE DEL PROYECTO>", project_name)
    dest.write_text(content, encoding="utf-8")
    log(f"  → wrote: {dest.name}")
    return True


def write_initial_adr(project_path: Path, project_name: str) -> None:
    """Seed ADR-001 documenting the memory architecture decision."""
    adr_path = project_path / ".claude/data/adrs/001-memory-architecture.md"
    if adr_path.exists():
        return
    adr_path.write_text(
        dedent(
            f"""\
            # ADR-001 — Arquitectura de memoria del proyecto

            **Fecha:** (rellenar al guardar)
            **Estado:** Aceptado
            **Proyecto:** {project_name}

            ## Contexto
            Adoptamos el framework agéntico definido en el plugin
            **Creador de Frameworks Agénticos** (basado en la arquitectura nO/TAOR
            + Supervisor + Subagentes + memoria de 6 capas + Claude Dreaming).

            ## Decisión
            - `CLAUDE.md` actúa como constitución del proyecto.
            - `MEMORY.md` es la memoria evolutiva (rellenada por Claude Dreaming).
            - El árbol `.claude/` contiene agents/, skills/, hooks/, sessions/,
              dreaming/, data/.
            - Política de retención de `sessions/`: 90 días, luego destilar.
            - Promoción de patrones de `MEMORY.md` a `CLAUDE.md`: vía PR humano.

            ## Consecuencias
            - + Cualquier sesión de Claude entra con contexto completo.
            - + Aprendizaje persiste entre sesiones.
            - − Requiere disciplina de mantenimiento (poda, destilación).
            - − Hay que decidir qué se commitea vs gitignora (ver README del plugin).

            ## Referencias
            - `references/architecture-overview.md` del plugin.
            - `references/memory-6-layers.md` del plugin.
            """
        ),
        encoding="utf-8",
    )
    log("  → seeded ADR-001 (memory architecture)")


def write_gitignore_addendum(project_path: Path) -> None:
    """Append .claude/ ignore rules to project's .gitignore."""
    gitignore = project_path / ".gitignore"
    block = dedent(
        """\
        # --- Creador de Frameworks Agénticos ---
        # Volatile session data — personal, do not commit
        .claude/sessions/
        .claude/dreaming/runs/
        # Audit logs may contain PII or secrets — review before committing
        .claude/data/audit.log
        .claude/data/pii-redactions.log
        """
    )
    if gitignore.exists():
        existing = gitignore.read_text(encoding="utf-8")
        if "Creador de Frameworks Agénticos" in existing:
            return
        gitignore.write_text(existing.rstrip() + "\n\n" + block, encoding="utf-8")
        log("  → appended .claude/ rules to .gitignore")
    else:
        gitignore.write_text(block, encoding="utf-8")
        log("  → created .gitignore with .claude/ rules")


def scaffold(project_path: Path, project_name: str) -> None:
    if not project_path.exists():
        log(f"creating project root: {project_path}")
        project_path.mkdir(parents=True)

    log(f"scaffolding framework in: {project_path}")

    # 1. .claude/ tree
    log("creating .claude/ tree...")
    for sub in CLAUDE_SUBDIRS:
        full = project_path / sub
        created = ensure_dir(full)
        if created:
            log(f"  → created: {sub}")
        ensure_gitkeep(full)

    # 2. CLAUDE.md & MEMORY.md
    log("copying root templates...")
    copy_template(
        TEMPLATES_DIR / "CLAUDE.md.template",
        project_path / "CLAUDE.md",
        project_name,
    )
    copy_template(
        TEMPLATES_DIR / "MEMORY.md.template",
        project_path / "MEMORY.md",
        project_name,
    )

    # 3. Sample agents
    log("copying sample agent archetypes...")
    src_agents = TEMPLATES_DIR / "agents"
    dst_agents = project_path / ".claude/agents"
    if src_agents.exists():
        for agent_file in src_agents.glob("*.md"):
            dest = dst_agents / agent_file.name
            if not dest.exists():
                dest.write_text(agent_file.read_text(encoding="utf-8"), encoding="utf-8")
                log(f"  → copied agent: {agent_file.name}")

    # 4. Example skill
    log("copying example skill...")
    src_example = TEMPLATES_DIR / "skills/example"
    dst_example = project_path / ".claude/skills/example"
    if src_example.exists() and not dst_example.exists():
        dst_example.mkdir(parents=True)
        for f in src_example.glob("*"):
            if f.is_file():
                (dst_example / f.name).write_text(
                    f.read_text(encoding="utf-8"), encoding="utf-8"
                )
        log(f"  → copied example skill")

    # 5. Hooks examples (committed as reference, not active)
    log("copying hook examples...")
    src_hooks = TEMPLATES_DIR / "hooks/examples.json"
    dst_hooks = project_path / ".claude/hooks/examples.json"
    if src_hooks.exists() and not dst_hooks.exists():
        dst_hooks.write_text(src_hooks.read_text(encoding="utf-8"), encoding="utf-8")
        log("  → copied hooks/examples.json (reference, adapt as needed)")

    # 6. Seed ADR
    log("writing seed ADR...")
    write_initial_adr(project_path, project_name)

    # 7. gitignore
    log("updating .gitignore...")
    write_gitignore_addendum(project_path)

    # 8. Done
    log("")
    log("✓ framework scaffolded successfully.")
    log("")
    log("Next steps:")
    log("  1. Open CLAUDE.md and fill in project-specific reglas inviolables.")
    log("  2. Open .claude/agents/ and prune/customize the archetypes.")
    log("  3. Start a Claude session and say: 'usa la skill framework-architect")
    log("     para revisar este framework' — la skill maestra hará un audit.")
    log("")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bootstrap the agentic framework of a project."
    )
    parser.add_argument(
        "--project-path",
        type=Path,
        required=True,
        help="Absolute path to the project directory (will be created if missing).",
    )
    parser.add_argument(
        "--project-name",
        type=str,
        required=True,
        help="Human-readable name of the project (e.g. 'Mi Web App').",
    )
    args = parser.parse_args()

    try:
        scaffold(args.project_path.resolve(), args.project_name)
    except Exception as exc:  # pragma: no cover
        print(f"[scaffold] error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
