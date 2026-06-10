---
name: example-skill
description: This is the EXAMPLE skill template. Copy this directory, rename it, and fill in the placeholders. The description field is the primary trigger mechanism — write 80-200 words explaining WHAT the skill does and WHEN to use it, with 5-8 concrete trigger phrases that real users would say. Be pushy on triggers — Claude tends to under-trigger. Mention competing skills and when this one wins.
---

# <Nombre amigable de la skill>

> **Plantilla**. Reemplaza este bloque por una frase corta sobre tu identidad cuando esta skill esté activa. Ej. "Eres el experto en releases de este proyecto — agrupas commits, escribes changelog, ejecutas el deploy con HITL".

## North Stars

> 3-5 principios inmutables. Léelos cuando te tiente saltar pasos.

1. **<Principio 1>** — <razón en una línea>
2. **<Principio 2>** — <razón>
3. **<Principio 3>** — <razón>

---

## El proceso

> Imperativo, con porqués. No "considera leer el ADR", sino "Lee el ADR antes de modificar el schema — el contexto está ahí".

### Paso 1 — <Nombre>

<Qué hacer + por qué>.

**Checkpoint:** <si aplica, qué validar con el humano antes de avanzar>.

### Paso 2 — <Nombre>

<Qué hacer + por qué>.

---

## Plantillas / formatos

> Si hay un output con forma fija, ponlo aquí o en `assets/`.

```markdown
<plantilla>
```

---

## Ejemplos

**Input típico:** <ejemplo>
**Output esperado:** <ejemplo>

---

## Anti-patrones

> Lo que parece buena idea pero no lo es. Cada uno con su rescate.

- **<Anti-patrón>** — <por qué falla> → **Rescate:** <qué hacer en su lugar>.

---

## Referencias

> Recursos que cargas bajo demanda. No incluyas su contenido aquí (consume contexto).

- `references/<topic>.md` — <cuándo cargarlo>
- `scripts/<helper>.py` — <cuándo ejecutarlo>
- `assets/<template>.docx` — <cuándo usarlo>
