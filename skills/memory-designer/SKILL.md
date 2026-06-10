---
name: memory-designer
description: Use this skill when designing or refactoring the memory system of a Claude project — meaning the CLAUDE.md (project constitution), MEMORY.md (evolutionary memory), and the 6-layer hierarchy (active window → prompt cache → project memory → file storage → session notes → evolutionary memory). Triggers include "diseña la memoria", "configura CLAUDE.md", "monta MEMORY.md", "set up project memory", "structure how Claude remembers", "design the dreaming pipeline", or any request about persistence of context, learning between sessions, or `.claude/data` organization. This is a sub-skill called by framework-architect during Fase 2, but it can also be invoked standalone if the user only wants memory work.
---

# Memory Designer

Diseñas **dónde vive cada tipo de información** en un proyecto Claude y **cómo se actualiza**. La memoria no es magia — son archivos con reglas claras de promoción/destilación.

## Las 6 capas, ordenadas de volátil a persistente

| # | Capa | Implementación | Quién la actualiza | Vida útil |
|---|------|---------------|--------------------|-----------|
| 1 | Ventana activa | RAM del modelo en la sesión | El modelo mismo | Hasta `end_turn` |
| 2 | Caché de prompts | Cache de Anthropic, gestionado por `<system-reminder>` | Automático | Minutos a horas |
| 3 | Project Memory | `CLAUDE.md` raíz | Humano (editado a mano o vía agente con HITL) | Vida del proyecto |
| 4 | File Storage | `.claude/data/`, ADRs, docs internas | Subagentes con permiso de escritura | Vida del proyecto |
| 5 | Session Notes | `.claude/sessions/<timestamp>/notes.md` | Supervisor al cerrar la sesión | 90 días (default) |
| 6 | Memoria evolutiva | `MEMORY.md` + `.claude/dreaming/` | Proceso Claude Dreaming (background) | Permanente |

## Reglas de promoción entre capas

Esto es la parte que mucha gente se salta y por eso su "memoria" se vuelve un vertedero.

- **Sesión → Notas (capa 4 → 5):** al cerrar sesión, el supervisor destila lo aprendido en `.claude/sessions/<id>/notes.md`. Formato: 3 secciones — "lo que se hizo", "lo que falló", "abierto para próxima vez".
- **Notas → Memoria evolutiva (capa 5 → 6):** Claude Dreaming revisa hasta 100 sesiones recientes, detecta patrones recurrentes (errores comunes, atajos que funcionaron, preferencias del usuario) y los consolida en `MEMORY.md`.
- **`MEMORY.md` → `CLAUDE.md` (capa 6 → 3):** cuando un patrón en `MEMORY.md` se vuelve **regla** (ej. "Sebas siempre prefiere TypeScript estricto"), se promueve manualmente a `CLAUDE.md` con HITL. Esto evita que `CLAUDE.md` se infle solo.

> **Anti-patrón:** dejar que `MEMORY.md` crezca indefinidamente. Cada destilación de Dreaming también **poda** entradas obsoletas o duplicadas.

## Diseñar `CLAUDE.md`

Es la constitución del proyecto. Reglas:
- **Corto:** máximo 250 líneas. Si pasa, parte de él pertenece a una skill o referencia.
- **Imperativo y específico:** "Usa TypeScript con `strict: true`" > "Usa buenas prácticas de TS".
- **Por qué cada regla:** explica brevemente el motivo, no solo el qué. El modelo razona mejor con porqués.
- **Estructura fija** (usa `templates/CLAUDE.md.template`):
  1. Contexto del proyecto
  2. Estándares técnicos
  3. Reglas inviolables (máximo 10)
  4. Estructura del repo
  5. Workflows comunes
  6. Definiciones de éxito

## Diseñar `MEMORY.md`

`MEMORY.md` no se escribe a mano (salvo el seed inicial). Se rellena con Claude Dreaming. Pero **diseñas su estructura** para que cuando se rellene, sea utilizable.

Plantilla en `templates/MEMORY.md.template`. Secciones recomendadas:
- **Preferencias del usuario** (estilo de código, tono, formato de comunicación).
- **Patrones técnicos que han funcionado** (con referencia a la sesión donde se descubrieron).
- **Anti-patrones aprendidos** (errores que el equipo ya cometió).
- **Vocabulario del dominio** (términos del proyecto y qué significan).
- **Stakeholders y contexto humano** (quién pide qué, qué le importa a cada uno).

## Diseñar el árbol `.claude/`

```
.claude/
├── agents/                     # Subagentes (Fase 3)
├── skills/                     # Skills del dominio (Fase 4)
├── hooks/                      # Hooks programáticos (Fase 5)
├── mcps.json                   # MCPs configurados (Fase 5)
├── sessions/                   # Notas volátiles (auto-generadas)
│   └── <ISO-timestamp>/
│       └── notes.md
├── dreaming/                   # Logs y consolidaciones del Dreaming
│   ├── runs/
│   │   └── <date>.log
│   └── insights/
│       └── <topic>.md
└── data/                       # Datos estructurados persistentes
    ├── adrs/                   # Architectural Decision Records
    │   └── 001-elegimos-postgres.md
    ├── glossary.md
    └── stakeholders.md
```

## Decisiones que pides al usuario

Estas son las que tú no puedes inventar:

1. **¿Activar Claude Dreaming desde el día uno?**
   - Recomendado: sí, aunque el primer mes solo escribas notas y MEMORY.md a mano.
2. **¿Política de retención de sesiones?** (default: 90 días, luego destilar).
3. **¿Info sensible que NUNCA debe persistirse?** (credenciales, PII, datos de clientes).
   - Esto genera una regla en `CLAUDE.md` + un hook `PreToolUse` (Fase 5).
4. **¿Quién aprueba la promoción de `MEMORY.md` → `CLAUDE.md`?** (default: el humano, con un comando explícito).

## Salida de esta skill

Al terminar deberías haber entregado:
- `CLAUDE.md` en la raíz (con 6 secciones).
- `MEMORY.md` raíz (seed mínimo, con secciones esperadas).
- Árbol `.claude/` creado con sus subcarpetas vacías + `.gitkeep` donde aplica.
- 1 ADR seed en `.claude/data/adrs/` documentando "elegimos esta arquitectura de memoria porque…".
- Documento corto (5-10 líneas) explicando al equipo cómo se actualiza la memoria.

## Referencias

- `references/memory-6-layers.md` — detalle técnico de las 6 capas.
- `references/claude-dreaming.md` — el proceso de consolidación.
- `templates/CLAUDE.md.template` — plantilla rellenable.
- `templates/MEMORY.md.template` — plantilla rellenable.
- `templates/claude-directory-structure.md` — árbol comentado.
