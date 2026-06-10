# Estructura comentada de `.claude/`

Esto es **el árbol canónico** del framework agéntico instalado en un proyecto. Cualquier proyecto que use el plugin Creador de Frameworks Agénticos debería terminar con esta estructura.

```
<proyecto>/
│
├── CLAUDE.md                    # Constitución (capa 3 de memoria).
│                                  Reglas, contexto, estándares. Máx 250 líneas.
│
├── MEMORY.md                    # Memoria evolutiva (capa 6).
│                                  Se rellena con Claude Dreaming. Solo
│                                  edición manual para el seed.
│
└── .claude/                     # El "cerebro" del proyecto.
    │
    ├── agents/                  # Subagentes especializados (Fase 3).
    │   ├── researcher.md          ├── Investiga, devuelve resumen ejecutivo.
    │   ├── coder.md               ├── Escribe código siguiendo CLAUDE.md.
    │   ├── reviewer.md            ├── Audita PRs contra estándares.
    │   └── <más>.md
    │
    ├── skills/                  # Skills del dominio (Fase 4).
    │   ├── <skill-1>/
    │   │   ├── SKILL.md         │   ├── Frontmatter + cuerpo imperativo.
    │   │   ├── references/      │   ├── Docs cargadas bajo demanda.
    │   │   ├── scripts/         │   ├── Helpers ejecutables.
    │   │   └── assets/          │   └── Plantillas/imágenes.
    │   └── <skill-2>/
    │
    ├── hooks/                   # Hooks programáticos (Fase 5).
    │   ├── pre-tool-use.json      ├── Sanitización, bloqueo, aprobación.
    │   ├── post-tool-use.json     ├── Auditoría, logs, notificaciones.
    │   ├── session-start.json     ├── Setup del entorno.
    │   ├── session-end.json       └── Cleanup + notas.
    │   └── user-prompt-submit.json
    │
    ├── mcps.json                # Conexiones MCP a sistemas externos (Fase 5).
    │                              Slack, GitHub, Drive, Postgres, etc.
    │                              Credenciales SOLO vía env vars.
    │
    ├── sessions/                # Notas volátiles por sesión (capa 5).
    │   └── 2026-05-15T14-32-00Z/
    │       └── notes.md         # Lo que se hizo / falló / quedó abierto.
    │                              Retención default: 90 días.
    │
    ├── dreaming/                # Proceso de consolidación (capa 6).
    │   ├── runs/                  ├── Logs de cada pasada de Dreaming.
    │   │   └── 2026-05-15.log
    │   └── insights/              └── Insights destilados antes de
    │       └── <topic>.md             promoverse a MEMORY.md.
    │
    └── data/                    # Datos persistentes estructurados (capa 4).
        │
        ├── adrs/                # Architectural Decision Records.
        │   ├── 001-elegimos-postgres.md
        │   ├── 002-arquitectura-de-memoria.md
        │   └── ...
        │
        ├── glossary.md          # Vocabulario del dominio.
        ├── stakeholders.md      # Personas y qué les importa.
        └── runbooks/            # Procedimientos operativos.
            └── deploy-production.md
```

## Reglas sobre la estructura

1. **No mover archivos entre carpetas a mano** sin actualizar referencias. El framework asume estas rutas.
2. **`sessions/` y `dreaming/runs/`** se rotan automáticamente. No archivar manualmente.
3. **`adrs/`** es append-only. Si una decisión cambia, escribir un ADR nuevo que supersede al viejo (no editar el viejo).
4. **`hooks/`, `mcps.json`** son CRÍTICOS: cambios aquí pueden romper la sesión entera. Siempre con HITL.
5. **Versionado en git:**
   - `CLAUDE.md`, `MEMORY.md`, `agents/`, `skills/`, `hooks/`, `data/` → **commit**.
   - `sessions/`, `dreaming/runs/` → **gitignore** (volátil, personal).
   - `mcps.json` → **commit la estructura**, pero env vars en `.env.example`.
   - `dreaming/insights/` → opcional, depende de si el equipo comparte aprendizaje.

## Inicialización

Para crear este árbol desde cero en un proyecto existente:

```bash
python scripts/scaffold_framework.py --project-path /ruta/al/proyecto --project-name "Mi Proyecto"
```

El script crea las carpetas, copia las plantillas, y deja `.gitkeep` donde aplica para que git las recoja.
