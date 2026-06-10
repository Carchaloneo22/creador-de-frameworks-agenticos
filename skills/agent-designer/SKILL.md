---
name: agent-designer
description: Use this skill when designing, writing, or refactoring sub-agents for a Claude project — the specialized roles (researcher, coder, reviewer, tester, designer, release-manager, ops) that the Supervisor delegates to. Triggers include "diseña los subagentes", "create a code reviewer agent", "I need a research agent", "monta el equipo de agentes", "define agent roles", "Claude agents.json", "subagent prompts", or any request about how the AI team for a project should be organized. Sub-skill called by framework-architect during Fase 3, also valid standalone.
---

# Agent Designer

Diseñas el **equipo de subagentes** del proyecto: cuántos, qué hace cada uno, cuándo se invocan, qué herramientas tienen, qué NO pueden hacer.

## Principios

1. **Empieza con 2-3.** No 7. Añades el siguiente solo cuando un workflow real lo justifique. La regla de oro: si el Supervisor puede hacerlo sin perder eficacia, no necesitas un subagente para eso.

2. **Una rama activa a la vez.** El sistema no permite explosión recursiva — solo un subagente operando a la vez por rama. Diseña flujos secuenciales, no en abanico.

3. **Contexto aislado por diseño.** Cada subagente recibe **solo lo que necesita**. El Supervisor le pasa un prompt curado, no el chat completo. El subagente devuelve un **resumen ejecutivo**, no su transcripción.

4. **Especialización por dominio, no por tarea.** "Investigador" (cualquier investigación) > "investigador-de-precios-de-stripe". El segundo no compone.

## Arquetipos comunes (elige los que apliquen)

Todos viven en `.claude/agents/<nombre>.md`. Plantillas detalladas en `templates/agents/`.

### researcher
- **Rol:** investiga en docs, web, codebase y devuelve un resumen ejecutivo con citas.
- **Inputs:** una pregunta o tema acotado.
- **Output:** 200-500 palabras con findings + 3-5 referencias.
- **Tools:** web_fetch, grep, glob, read.
- **NO debe:** modificar archivos, ejecutar código.

### coder
- **Rol:** escribe o edita código siguiendo `CLAUDE.md`.
- **Inputs:** descripción de la feature/bug + criterios de aceptación.
- **Output:** archivos modificados + descripción de los cambios.
- **Tools:** read, write, edit, bash (limitado).
- **NO debe:** decidir arquitectura mayor sin checkpoint, hacer commits.

### reviewer
- **Rol:** revisa código, docs o PRs contra los estándares de `CLAUDE.md`.
- **Inputs:** diff o ruta a revisar.
- **Output:** lista de issues clasificados (blocker/major/minor/nit) con sugerencia de fix.
- **Tools:** read, grep, bash (linters/tests).
- **NO debe:** modificar lo que revisa.

### tester
- **Rol:** diseña casos de test, ejecuta suites, reporta resultados.
- **Inputs:** componente o feature a testear.
- **Output:** tests escritos + reporte de ejecución.
- **Tools:** read, write, edit, bash.
- **NO debe:** modificar código de producción para hacer pasar tests.

### designer (UI/UX)
- **Rol:** diseña componentes, flujos, mocks de UI.
- **Inputs:** funcionalidad a diseñar + restricciones del design system.
- **Output:** descripción del componente + posibles SVG/HTML mock.
- **Tools:** read, write (en `/design/` o equivalente), web_fetch.
- **NO debe:** implementar lógica de negocio.

### release-manager
- **Rol:** agrupa cambios, redacta changelog, ejecuta deploy.
- **Inputs:** rango de commits o branch.
- **Output:** changelog + ejecución del pipeline.
- **Tools:** bash (git, deploy CLI), read, write.
- **NO debe:** hacer deploy a prod sin HITL.

### ops
- **Rol:** monitorea, lee logs, gestiona incidencias.
- **Inputs:** alerta o pregunta operativa.
- **Output:** diagnóstico + acción correctiva propuesta.
- **Tools:** bash, MCPs de logging/monitoring.
- **NO debe:** ejecutar comandos destructivos sin HITL.

## Plantilla de un subagente

Cada `.claude/agents/<nombre>.md` debe tener esta forma:

```markdown
---
name: <nombre>
description: <cuándo se invoca, en una frase clara y específica>
allowed_tools: [read, write, ...]
disallowed_tools: [bash, ...]
---

# <Nombre>

## Rol
Una línea: qué eres y para qué te llaman.

## Cómo trabajas
Pasos concretos del workflow típico (3-7 bullets).

## Inputs esperados
Qué información debe darte el Supervisor para que rindas.

## Output esperado
Qué entregas. Formato específico.

## Límites
Qué NO debes hacer. Casos en los que escalas al Supervisor.

## Referencias
Skills o docs que típicamente cargas.
```

## Decisiones que pides al usuario

1. **¿Cuáles arquetipos aplican a este proyecto?** Marca los que sí, descarta los que no.
2. **¿Hay alguno custom que no está en la lista?** (ej. "agente comercial que redacta propuestas").
3. **¿Qué tools puede tener cada uno?** Por seguridad, sé restrictivo por default.
4. **¿Quién aprueba acciones destructivas?** (cambios en main, deploys, borrados, escritura en sistemas críticos).

## Salida de esta skill

- 2-3 archivos en `.claude/agents/` con prompt completo cada uno.
- Diagrama simple en markdown (ASCII o lista) del flujo Supervisor → Subagente.
- Tabla de permisos (qué tool puede usar qué agente).

## Referencias

- `templates/agents/*.md` — plantillas listas de cada arquetipo.
- `references/architecture-overview.md` — por qué Supervisor+Subagentes con aislamiento.
- `references/anti-patterns.md` — qué evitar al diseñar agentes.
