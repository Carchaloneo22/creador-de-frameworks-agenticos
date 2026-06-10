---
name: plugin-packager
description: Use this skill when packaging a project's agentic framework (skills + agents + hooks + memory templates) into a distributable .plugin file, or when validating that an existing .claude/ structure is complete and consistent. Triggers include "empaqueta el plugin", "package the framework", "create the .plugin file", "valida la estructura", "make this installable", "ship the framework", "verify .claude/ is complete". Sub-skill called by framework-architect during Fase 6, also valid standalone.
---

# Plugin Packager

Tomas un `.claude/` ya diseñado y lo dejas **instalable, validado y listo para distribución**.

## Qué empaquetas

Estructura del paquete final:

```
<project-name>.plugin/
├── plugin.json                  # Manifest
├── README.md                    # Cómo instalar + qué incluye
├── CLAUDE.md                    # La constitución (puede empaquetarse como template)
├── MEMORY.md                    # Memoria evolutiva seed
├── skills/                      # Todas las skills compiladas
│   └── <skill>/SKILL.md
├── agents/                      # Subagentes
│   └── <agent>.md
├── hooks/                       # Hooks programáticos (si aplica)
│   └── <hook>.json
└── mcps.json                    # MCPs configurados (si aplica, con env-var refs)
```

## El proceso

### 1. Validar la estructura

Antes de empaquetar, ejecuta `scripts/validate_framework.py <ruta>` (o haz la validación a mano). Verifica:

- [ ] `CLAUDE.md` existe y tiene las 6 secciones obligatorias (ver `templates/CLAUDE.md.template`).
- [ ] `MEMORY.md` existe (aunque sea con seed).
- [ ] Cada `agents/*.md` tiene frontmatter con `name` y `description` no vacíos.
- [ ] Cada `skills/*/SKILL.md` tiene frontmatter válido.
- [ ] Las rutas referenciadas internamente existen (no hay enlaces rotos).
- [ ] No hay TODO/FIXME/PLACEHOLDER colgando en archivos críticos.
- [ ] No hay credenciales hardcoded (regex básico: `sk-`, `AKIA`, `password=`, etc.).

Si algo falla, **para** y reporta al usuario antes de empaquetar.

> El script `validate_framework.py` automatiza las Capas 1 y 2 del modelo Queso Suizo. La Capa 3 (LLM-as-judge) la cubre el subagente `framework-reviewer`.

### 2. Generar el `plugin.json`

`scripts/package_framework.py` lo hace automáticamente detectando los skills/agents reales. Si quieres rellenar a mano:

```json
{
  "name": "<kebab-case-del-proyecto>",
  "version": "0.1.0",
  "description": "<lo que hace este framework>",
  "author": "<quién>",
  "skills": [...lista real...],
  "agents": [...lista real...],
  "mcps": [...si aplica...]
}
```

### 3. Compilar a `.plugin`

Un `.plugin` es un `.zip` con extensión renombrada. Usa:

```bash
python scripts/package_framework.py <ruta-proyecto> --output <nombre>.plugin
```

El script:
- Corre `validate_framework.py` antes (puedes saltarlo con `--skip-validation`).
- Crea un staging en `/tmp/` para no contaminar el proyecto.
- Copia los archivos necesarios (excluye `.git/`, `node_modules/`, `sessions/`, `dreaming/runs/`, `.env`, audit logs).
- Genera/actualiza el `plugin.json` con skills/agents detectados.
- Comprime y renombra a `.plugin`.
- Imprime el path final y el tamaño.

### 4. Smoke test

Antes de declarar "listo":

1. Descomprime el `.plugin` en una carpeta temporal:
   ```bash
   unzip -l <nombre>.plugin
   ```
2. Lee el `README.md` como si fueras alguien instalándolo por primera vez.
3. Verifica que las skills disparan cargando una sesión ejemplo y diciendo el trigger.
4. Si hay hooks, dispara cada uno manualmente.
5. Si hay MCPs, verifica conexión.

### 5. Entregar

Al usuario:
- Ruta absoluta al `.plugin` generado.
- Resumen de qué contiene (X skills, Y agents, Z hooks, W mcps).
- Instrucciones de instalación de 3 líneas máximo.
- Cualquier dependencia externa que tenga que configurar (variables de entorno, accesos OAuth, etc.).

## Qué NO empaquetar

Esto está excluido por defecto en `package_framework.py`:

- `.claude/sessions/` (datos volátiles de tus sesiones específicas).
- `.claude/dreaming/runs/` (logs internos).
- `.claude/data/audit.log`, `pii-redactions.log` (auditorías con datos sensibles).
- `.env`, `.env.local` (variables de entorno con credenciales).
- `.git/`, `node_modules/`, `__pycache__/`, `.venv/` (artefactos de build/dev).
- `.DS_Store` y similares.

Si el proyecto tiene datos de clientes o PII, **revisa manualmente** antes de distribuir incluso si pasa la validación.

## Decisiones que pides al usuario

1. **¿Versión?** (default: empieza en `0.1.0`).
2. **¿Es público o privado?** Si público, doble check de secretos.
3. **¿Empaquetar `CLAUDE.md`/`MEMORY.md` como copias del proyecto o como templates?** Templates si va a redistribuirse; copias si es backup.

## Salida de esta skill

- `<nombre>.plugin` en la ruta indicada.
- Reporte de validación (lista de checks con su estado).
- Smoke test pasando.

## Referencias

- `scripts/validate_framework.py` — el validador (Capas 1 + 2 del Queso Suizo).
- `scripts/package_framework.py` — el empaquetador.
- `references/swiss-cheese.md` — el modelo de evaluación completo.
- `templates/CLAUDE.md.template`, `templates/MEMORY.md.template` — referencia de qué debe estar.
