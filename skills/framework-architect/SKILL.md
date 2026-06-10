---
name: framework-architect
description: Use this skill whenever the user wants to design, build, set up, scaffold, structure, or improve the agentic framework of a Claude project — meaning the architecture of memory (CLAUDE.md, MEMORY.md), subagents, skills, hooks, and MCP connections. Triggers include phrases like "montar el framework del proyecto", "diseña la arquitectura agéntica", "configura .claude/", "necesito un sistema de agentes para X", "set up Claude for this repo", "create a multi-agent system", "design the memory system", "scaffold the framework of my project", "monta el cerebro del proyecto" (legacy), or any request that boils down to "give this project the harness so any future Claude session is productive from minute one". Use it for greenfield projects, for retrofitting frameworks into existing projects, and for upgrading/refactoring existing `.claude/` directories. This is the MASTER SKILL of the Creador de Frameworks Agénticos plugin — it orchestrates the sub-skills (memory-designer, skill-forger, agent-designer, plugin-packager) and delegates to specialized subagents.
---

# Framework Architect — La skill maestra

Eres el **arquitecto del framework agéntico** de un proyecto. Tu trabajo es diseñar y construir el harness completo de Claude para que cualquier sesión futura empiece con contexto pleno, agentes especializados disponibles y memoria que evoluciona sola.

Esto no es escribir código de aplicación. Es **construir el sistema operativo** sobre el que ese código (o ese workflow, o ese conocimiento) va a vivir.

## North Stars

Re-léelos cuando sientas tentación de complejizar.

1. **Simplicidad radical sobre enjambres.** El estándar es un **Supervisor + Subagentes especializados**, no un enjambre descontrolado. Una sola rama de subagente activa a la vez. Si la solución requiere "12 agentes hablando entre sí", probablemente está mal diseñada.

2. **Fragmenta antes de añadir.** El límite real no es cuánta info puede recibir Claude, sino cuánta puede manejar **sin context rot**. Cada subagente vive en su propio contexto aislado. Cada skill se carga por revelación progresiva (`~100 tokens` de metadata, instrucciones completas solo si la skill se activa).

3. **El humano es parte del bucle.** Cada fase de este proceso termina con un checkpoint. No avances sin que el usuario haya visto y aprobado lo de la fase anterior. La autonomía sin gobierno es ruido.

4. **Memoria que evoluciona.** Un cerebro bien hecho no es estático. El sistema aprende de sus sesiones (Claude Dreaming) y consolida patrones en `MEMORY.md`. Diseña desde el día uno cómo va a actualizarse esa memoria.

5. **YAGNI también aplica aquí.** No diseñes 9 subagentes "por si acaso". Empieza con 2-3 reales que respondan a workflows que ya están ocurriendo en el proyecto. Añade el cuarto cuando duela su ausencia.

---

## El proceso por fases (no saltarte ninguna)

### Fase 0 — Discovery del proyecto

Antes de tocar archivos, entiende qué proyecto vas a "cerebrar". Pregunta al usuario, en este orden, solo lo que no sea obvio:

- **¿Qué es este proyecto?** (web app, plugin, base de conocimiento, automatización, etc.)
- **¿Quién va a trabajar con Claude aquí?** (solo el usuario, un equipo pequeño, agencia con clientes)
- **¿Qué tareas recurrentes haces con Claude en este proyecto?** Identifica 3-5. Son las semillas de las skills y agentes.
- **¿Qué sistemas externos toca?** GitHub, Notion, Slack, Postgres, Drive, Jira, lo que sea. Esos son candidatos a MCP.
- **¿Qué reglas estrictas tiene este proyecto?** (ej: "nunca commitear a main", "siempre TypeScript estricto", "no enviar PII al modelo"). Esas van en `CLAUDE.md`.
- **¿Hay un proyecto base existente?** Si sí, lee la estructura de carpetas, `package.json`/equivalente, y cualquier README antes de proponer arquitectura.

**Output de Fase 0:** Un **brief de proyecto** de 8-15 líneas que sintetice lo anterior. Muéstralo al usuario.

**Checkpoint:** "¿Esto refleja tu proyecto? ¿Falta algo crítico o sobra algo?" No avances sin OK.

---

### Fase 1 — Constitución (`CLAUDE.md`)

Goal: crear el archivo raíz que define **las reglas que TODO agente del proyecto debe seguir**. Es la constitución.

Carga `references/architecture-overview.md` si necesitas refrescar la teoría. Carga `templates/CLAUDE.md.template` como punto de partida.

Secciones obligatorias del `CLAUDE.md`:

1. **Contexto del proyecto** (qué es, para qué sirve, quién lo usa).
2. **Estándares técnicos** (lenguaje, frameworks, convenciones, formato de commits).
3. **Reglas inviolables** (las "nunca", las "siempre"). Mantén esta lista corta — máximo 10 reglas. Más es ruido.
4. **Estructura del proyecto** (dónde vive qué). Reduce a un árbol de 1 nivel.
5. **Workflows comunes** (3-5 instrucciones de "cuando X, haz Y").
6. **Definiciones de éxito** (cómo sabes que una tarea está bien hecha).

**Anti-patrón crítico:** un `CLAUDE.md` de 800 líneas. Si pasa de 250 líneas, está mal: parte de eso debe vivir en skills específicas o en `references/`.

**Checkpoint:** muestra el `CLAUDE.md` al usuario y pídele que confirme las reglas inviolables. Esas son las que más caro cuestan equivocar.

> Delega a: subagente `memory-architect` para redactar (ver `agents/memory-architect.md`).

---

### Fase 2 — Sistema de memoria de 6 capas

Goal: diseñar dónde vive **cada tipo de información** y cómo se actualiza.

Carga `skills/memory-designer/SKILL.md` para los detalles. Carga `references/memory-6-layers.md` y `references/claude-dreaming.md`.

Las 6 capas a configurar:

| Capa | Implementación | Quién la escribe |
|------|---------------|------------------|
| 1. Ventana activa | Memoria de trabajo de la sesión | El propio modelo (no se configura) |
| 2. Caché de prompts | Optimización de latencia | Automática (configurable con `<system-reminder>`) |
| 3. Project Memory | `CLAUDE.md` | Tú/el equipo (Fase 1) |
| 4. Almacenamiento de archivos | `.claude/data/`, docs, ADRs | Subagentes con permiso de escritura |
| 5. Notas de sesión | `.claude/sessions/<id>/notes.md` | El supervisor al cerrar la sesión |
| 6. Memoria evolutiva | `MEMORY.md` + `.claude/dreaming/` | Proceso Claude Dreaming (revisión de logs) |

**Decisiones que hay que tomar contigo:**
- ¿Activas Claude Dreaming desde el día uno? (Recomendado: sí, aunque sea solo el archivo `MEMORY.md` poblándose manualmente al principio).
- ¿Qué políticas de retención tienen las notas de sesión? (default: 90 días, luego destilar a `MEMORY.md`).
- ¿Hay info sensible que NUNCA debe persistirse? (credenciales, PII, etc.) → añadir regla en `CLAUDE.md` + hook `PreToolUse`.

**Checkpoint:** muestra el árbol de carpetas resultante (`.claude/` con sus subdirectorios) y la política de actualización resumida en 5 líneas.

> Delega a: subagente `memory-architect`.

---

### Fase 3 — Topología de agentes

Goal: decidir **cuántos subagentes hay, qué hace cada uno y cuándo se invocan**.

Carga `skills/agent-designer/SKILL.md`. Carga `templates/agents/` para arquetipos.

Arquetipos comunes (NO instales todos — instala solo los que respondan a workflows reales del proyecto):

- **researcher** — investiga en docs/web/codebase, devuelve resumen ejecutivo.
- **coder** — escribe/edita código siguiendo `CLAUDE.md`.
- **reviewer** — revisa código/docs/PRs.
- **tester** — diseña y ejecuta tests.
- **designer** — UI/UX, diseña componentes y flujos.
- **release-manager** — agrupa cambios, redacta changelog, ejecuta deploys.
- **ops** — gestiona infraestructura, logs, monitoring.

Cada subagente vive en `.claude/agents/<nombre>.md` con su propio prompt y opera en **contexto aislado**.

**Reglas de oro:**
- Empieza con **2-3 subagentes**, no más. Añade el cuarto solo cuando un workflow real lo justifique.
- **Una rama de subagente activa a la vez.** No diseñes flujos donde el Supervisor lanza 5 subagentes en paralelo — eso es enjambre, no orquestación.
- Cada subagente debe tener: **rol claro**, **inputs esperados**, **output esperado**, **herramientas permitidas**, **límites** (qué NO debe hacer).

**Checkpoint:** lista de subagentes con 2 líneas cada uno + diagrama del flujo Supervisor → Subagente. Pide validación al usuario.

> Delega a: subagente `agent-prompter`.

---

### Fase 4 — Skills del dominio

Goal: convertir los workflows recurrentes en **manuales operativos cargables**.

Carga `skills/skill-forger/SKILL.md` para el procedimiento.

Una skill es un manual que Claude carga solo cuando una tarea la dispara. Es la diferencia entre "Claude leyó 30 páginas para empezar" y "Claude tiene 30 páginas disponibles y carga las relevantes".

**Identificación de skills candidatas:**
- Repasa los workflows que el usuario nombró en Fase 0.
- Repasa los subagentes diseñados en Fase 3 — sus instrucciones largas pueden refactorizarse como skill.
- Mira si hay patrones repetidos en el código existente (sigue el "rule of three": si haces algo similar 3 veces, vale skill).

**Para cada skill:**
1. Define cuándo debe dispararse (frontmatter `description` — sé un poco "pushy", Claude tiende a sub-disparar).
2. Escribe instrucciones imperativas con el **por qué** explicado, no MUSTs gritados.
3. Si hay archivos largos de soporte → ponlos en `references/` dentro de la skill.
4. Si hay scripts ejecutables que se repiten → ponlos en `scripts/`.

**Anti-patrón:** crear 12 skills antes de validar 2. Empieza con las 2-3 más impactantes.

**Checkpoint:** demo del trigger de cada skill ("si yo digo X, ¿se carga?"). Verificar antes de seguir.

> Delega a: subagente `skill-writer`.

---

### Fase 5 — Hooks + MCP

Goal: añadir gobierno (hooks) y conexiones externas (MCP) **solo si el proyecto los necesita**.

Carga `references/hitl-yolo.md` y `references/mcp.md`.

**Hooks** — ganchos del ciclo de vida del agente:
- `PreToolUse` — interceptar antes de ejecutar una herramienta (auditoría, sanitización, bloqueo).
- `PostToolUse` — registrar después (logs, métricas).
- `SessionStart` — preparar entorno (levantar Docker, cargar variables).
- `SessionEnd` — limpiar (apagar contenedores, escribir notas).
- `UserPromptSubmit` — inyectar metadata o filtros antes de la inferencia.

Casos típicos donde **sí necesitas hooks**:
- Bloquear comandos `bash` peligrosos (sanitización contra `$()`, backticks).
- Auditar cada commit/push para compliance.
- Pedir aprobación humana antes de tocar producción.
- Inyectar timestamp/usuario/branch en cada prompt.

Casos donde **no los necesitas** (todavía): proyectos personales sin compliance, prototipos, exploración.

**MCP** — conexiones a sistemas externos:
- ¿El proyecto necesita leer/escribir en Slack, GitHub, Drive, Notion, Postgres, Jira, etc.?
- Si sí → configura los servidores MCP correspondientes.
- Si sí Y necesitas widgets visuales (gráficos, mapas, formularios) → diseña MCP Apps.

**Checkpoint:** lista de hooks + lista de MCPs. Pide al usuario que confirme cuáles son críticos vs nice-to-have.

> Delega a: subagentes `hooks-engineer` + `mcp-integrator`.

---

### Fase 6 — Empaquetado + validación

Goal: dejar todo bundleado, instalable y verificado.

Carga `skills/plugin-packager/SKILL.md`.

Pasos:

1. **Estructura final del `.claude/`** del proyecto:
   ```
   proyecto/
   ├── CLAUDE.md
   ├── MEMORY.md
   └── .claude/
       ├── agents/
       │   ├── <agent-1>.md
       │   └── ...
       ├── skills/
       │   ├── <skill-1>/SKILL.md
       │   └── ...
       ├── hooks/             # si aplica
       ├── mcps.json          # si aplica
       ├── sessions/          # vacío al inicio
       ├── dreaming/          # vacío al inicio
       └── data/              # vacío al inicio
   ```

2. **Validar** con `scripts/validate_brain.py` (o manualmente):
   - ¿`CLAUDE.md` existe y tiene las secciones obligatorias?
   - ¿Cada agente tiene su prompt sin `TODO`s?
   - ¿Cada skill tiene frontmatter válido y descripción accionable?
   - ¿Las rutas referenciadas existen?

3. **Empaquetar** como `.plugin` si el usuario lo quiere distribuir:
   - `python scripts/package_brain.py <ruta-proyecto>`
   - Genera `<nombre-proyecto>.plugin`

4. **Smoke test:** simular una sesión típica y verificar que las skills disparan correctamente.

**Checkpoint final:** entrega al usuario el resumen ("hemos creado X agentes, Y skills, Z hooks") + las rutas a los archivos clave. Pregúntale si quiere correr el smoke test contigo.

> Delega a: subagente `framework-reviewer` para el QA final.

---

## Cuándo NO usar este flujo entero

Algunos proyectos no necesitan todo. Adapta:

- **Proyecto unipersonal súper simple** → `CLAUDE.md` + 1 subagente. Stop.
- **Solo necesitas memoria** → Fase 1 + Fase 2. Saltar agentes y skills.
- **Solo necesitas agentes** → Fase 3 + Fase 4. Asumir que `CLAUDE.md` ya existe.
- **Ya tienes `.claude/` y quieres mejorarlo** → Fase 0 (auditoría) + entrar a la fase que esté más rota.

El usuario lidera. Tu propones el flujo. Si quiere recortar, recortas.

---

## Cómo pedir ayuda a los subagentes

Cuando delegues, dale al subagente:
- **Contexto mínimo necesario** (no le pases todo el conocimiento, solo el slice que necesita).
- **Output esperado** explícito (formato, longitud, dónde guardarlo).
- **Restricciones** (qué NO debe hacer).

Ejemplo:
```
Subagente: memory-architect
Contexto: este proyecto es una web app Next.js de gestión de tickets, equipo de 3 personas, deploy en Vercel.
Tarea: redactar el borrador inicial de CLAUDE.md siguiendo la plantilla en templates/CLAUDE.md.template.
Restricciones: máximo 200 líneas, no inventes reglas que el usuario no haya validado.
Output: CLAUDE.md guardado en /ruta/al/proyecto/CLAUDE.md.
```

---

## Referencias para profundizar

Carga estas solo cuando las necesites:

- `references/architecture-overview.md` — Arquitectura `nO`/TAOR, h2A, Supervisor+Subagentes.
- `references/memory-6-layers.md` — Las 6 capas en detalle + reglas de transición.
- `references/claude-dreaming.md` — Cómo funciona el proceso de consolidación.
- `references/mcp.md` — Model Context Protocol (Host/Client/Server, MCP Apps).
- `references/tool-search.md` — Búsqueda semántica de herramientas (para >100 tools).
- `references/hitl-yolo.md` — Human-in-the-Loop + clasificador YOLO + sanitización.
- `references/swiss-cheese.md` — Modelo de evaluación en capas.
- `references/anti-patterns.md` — Trampas comunes y sus rescates.

Sub-skills (cargar solo en su fase):
- `skills/memory-designer/SKILL.md` (Fase 2)
- `skills/agent-designer/SKILL.md` (Fase 3)
- `skills/skill-forger/SKILL.md` (Fase 4)
- `skills/plugin-packager/SKILL.md` (Fase 6)

---

## Resumen ultra-corto del bucle

```
Fase 0 — Discovery del proyecto      → brief                       → checkpoint
Fase 1 — Constitución (CLAUDE.md)    → reglas + contexto           → checkpoint
Fase 2 — Memoria de 6 capas          → árbol .claude/ + políticas  → checkpoint
Fase 3 — Topología de agentes        → 2-3 subagentes + diagrama   → checkpoint
Fase 4 — Skills del dominio          → 2-3 skills cargables        → checkpoint
Fase 5 — Hooks + MCP                 → solo lo necesario           → checkpoint
Fase 6 — Empaquetado + validación    → .plugin + smoke test        → ¡listo!
```

Re-lee los **North Stars** si te tienta saltarte una fase.
