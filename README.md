# Creador de Frameworks Agénticos

Un meta-plugin para construir el **framework agéntico completo de un proyecto Claude**: arquitectura de memoria, skills especializadas, subagentes, hooks y conexiones MCP. Basado en los manuales internos sobre arquitectura `nO`/TAOR, orquestación Supervisor + Subagentes, memoria de 6 capas y Claude Dreaming.

## Glosario rápido — qué es cada cosa

| Componente | Qué es | Dónde vive |
|------------|--------|------------|
| **Framework agéntico** | El conjunto completo: la "personalidad operativa" del proyecto | `.claude/` + raíz |
| **Memoria de proyecto** | La constitución: reglas, contexto, estándares | `CLAUDE.md` (raíz) |
| **Memoria evolutiva** | Lo que el sistema aprende entre sesiones | `MEMORY.md` (raíz) |
| **Skills** | Manuales cargables on-demand para workflows recurrentes | `.claude/skills/*/SKILL.md` |
| **Sub-agentes** | Especialistas con contexto aislado | `.claude/agents/*.md` |
| **Hooks** | Ganchos del ciclo de vida (intercepción + gobierno) | `.claude/hooks/` |
| **MCPs** | Conectores a sistemas externos (Slack, GitHub, DBs…) | `.claude/mcps.json` |
| **Plugin** | El bundle empaquetado de todo lo anterior | `<nombre>.plugin` |
| **Claude Dreaming** | Proceso background que destila aprendizaje | `.claude/dreaming/` |

## ¿Qué hace este plugin?

Cuando lo invocas (o cuando dices algo como "vamos a montarle el framework a este proyecto"), Claude entra en modo **arquitecto de framework** y te guía por fases para diseñar y construir:

1. **La constitución del proyecto** — `CLAUDE.md`: reglas, estándares, contexto de negocio.
2. **El sistema de memoria** — `MEMORY.md` evolutivo + jerarquía de 6 capas + reglas de actualización.
3. **El equipo de subagentes** — Supervisor + especialistas con contextos aislados.
4. **Las skills del dominio** — manuales operativos para los workflows recurrentes.
5. **Los hooks de gobierno** — `PreToolUse`, `PostToolUse`, `SessionStart`, etc.
6. **Las conexiones MCP** — qué sistemas externos conecta.
7. **El empaquetado** — todo bundleado como `.plugin` instalable.

Todo siguiendo la disciplina de **simplicidad radical** sobre enjambres descontrolados, con HITL (Human-in-the-Loop) en cada decisión crítica.

## Cómo se usa

### Opción A — Conversacional (más común)

Solo dile a Claude algo como:

- "Necesito montar el framework de mi proyecto X"
- "Diseña la arquitectura agéntica de [proyecto]"
- "Crea el sistema de memoria y agentes para esta app"
- "Quiero el framework completo de Claude para este repo"

La skill maestra (`framework-architect`) se dispara y conduce el proceso por fases.

### Opción B — Vía slash command

```
/creador-de-frameworks-agenticos:framework-architect
```

### Opción C — Vía script (bootstrap rápido)

Para crear el esqueleto directamente en un proyecto existente:

```bash
python scripts/scaffold_framework.py --project-path /ruta/al/proyecto --project-name "Mi Proyecto"
```

Genera el árbol mínimo (`.claude/`, `CLAUDE.md`, `MEMORY.md`, ejemplos) listo para iterar con Claude.

## Estructura del plugin

```
Creador de Frameworks Agénticos/
├── plugin.json                    # Manifest
├── README.md                      # Este archivo
├── skills/                        # Skills que el plugin instala
│   ├── framework-architect/       # SKILL MAESTRA — entry point
│   ├── memory-designer/           # Diseña CLAUDE.md + MEMORY.md + 6 capas
│   ├── skill-forger/              # Crea skills personalizadas del proyecto
│   ├── agent-designer/            # Diseña subagentes especializados
│   └── plugin-packager/           # Empaqueta todo como .plugin
├── agents/                        # Subagentes que el plugin proporciona
│   ├── framework-supervisor.md    # Orquestador meta
│   ├── memory-architect.md
│   ├── skill-writer.md
│   ├── agent-prompter.md
│   ├── hooks-engineer.md
│   ├── mcp-integrator.md
│   └── framework-reviewer.md
├── templates/                     # Plantillas listas para copiar
│   ├── CLAUDE.md.template
│   ├── MEMORY.md.template
│   ├── claude-directory-structure.md
│   ├── agents/                    # Arquetipos de subagentes
│   ├── skills/                    # Esqueleto de skill
│   └── hooks/                     # Ejemplos de hooks
├── references/                    # Documentación de fondo (cargada bajo demanda)
│   ├── architecture-overview.md
│   ├── memory-6-layers.md
│   ├── claude-dreaming.md
│   ├── mcp.md
│   ├── tool-search.md
│   ├── hitl-yolo.md
│   ├── swiss-cheese.md
│   └── anti-patterns.md
└── scripts/                       # Helpers ejecutables
    ├── scaffold_framework.py      # Bootstrap del .claude/ en un proyecto
    ├── validate_framework.py      # Verifica estructura y consistencia
    └── package_framework.py       # Empaqueta como .plugin
```

## La filosofía en una frase

> **El éxito no depende de cuánta información le das al agente, sino de cómo la fragmentas.** Un Supervisor delgado que delega a subagentes en contextos aislados, con skills cargadas progresivamente y memoria que evoluciona en segundo plano.

## Mapa de las fases

```
Fase 0 — Discovery del proyecto       → product brief                  → checkpoint
Fase 1 — Constitución (CLAUDE.md)     → reglas + contexto + estándares  → checkpoint
Fase 2 — Diseño de memoria            → 6 capas + reglas de update      → checkpoint
Fase 3 — Topología de agentes         → supervisor + especialistas      → checkpoint
Fase 4 — Skills del dominio           → 1-N skills con ejemplos         → checkpoint
Fase 5 — Hooks + MCP                  → gobierno + conexiones externas  → checkpoint
Fase 6 — Empaquetado + validación     → .plugin + smoke tests           → ¡listo!
```

Cada fase tiene su skill especializada y su(s) subagente(s). Las fases avanzan solo cuando tú das luz verde.

## Renombrar la carpeta (opcional)

La carpeta actualmente se llama `Desarrollador de cerebros y sistemas claude` por motivos históricos. Si quieres que coincida con el nombre del plugin, renómbrala manualmente desde tu sistema operativo a `Creador de Frameworks Agénticos` y los enlaces internos del plugin seguirán funcionando (todos son relativos).

## Créditos

Basado en los manuales internos:
- *Arquitectura de Orquestación Agéntica en Claude Cowork*
- *Arquitectura Maestra para Agentes de IA Profesionales*
- *Arquitectura de Sistemas Agénticos y Colaboración Avanzada en Claude*
- *Manual Técnico de Desarrollo: Arquitectura y Construcción de Agentes con Claude*
