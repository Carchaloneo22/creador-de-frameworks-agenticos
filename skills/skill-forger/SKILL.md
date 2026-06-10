---
name: skill-forger
description: Use this skill when crafting NEW skills specifically tailored to a project — domain-specific manuals like "how to deploy", "how to onboard a customer", "how to investigate a Sentry alert", "how we write our copy". Triggers include "crea una skill para X", "convierte este workflow en skill", "make this a reusable skill", "diseña la skill de Y", "skill para el dominio de…", or anytime a recurring project workflow is identified. Sub-skill called by framework-architect during Fase 4, also valid standalone.
---

# Skill Forger

Conviertes **workflows recurrentes del proyecto** en skills cargables. Una skill bien hecha es la diferencia entre Claude "leyendo 30 páginas antes de empezar" y Claude "teniendo 30 páginas disponibles y cargando solo las que aplican".

## Cuándo merece la pena crear una skill

Crea una skill si **cumple los tres**:

1. **Frecuencia.** El workflow ocurre al menos cada 1-2 semanas. Si es cada 6 meses, no compensa.
2. **Pasos no obvios.** Hay decisiones, atajos o pitfalls que sin el manual el modelo va a equivocar. Si es "trivial", no compensa.
3. **Output objetivo.** Hay manera de saber si el resultado es bueno o no. Skills con outputs subjetivos (estilo de escritura, diseño) también valen, pero son más difíciles de evaluar.

> Regla de oro: si hiciste el workflow 3 veces y la tercera consultaste tus propias notas, vale skill.

## Anatomía de una skill

```
skill-name/
├── SKILL.md             # frontmatter + cuerpo
├── references/          # docs largas que solo se cargan cuando se necesitan
│   ├── topic-a.md
│   └── topic-b.md
├── scripts/             # ejecutables (no consumen contexto al cargarse)
│   └── helper.py
└── assets/              # plantillas, imágenes, fonts
    └── template.docx
```

### Frontmatter

```yaml
---
name: descriptive-kebab-case
description: WHAT it does AND WHEN to trigger. Be a bit pushy — Claude tends to under-trigger.
---
```

Reglas del `description`:
- Empieza con "Use this skill when…" o equivalente.
- Lista frases/contextos disparadores concretos.
- Si compite con otra skill, di cuándo gana esta vs la otra.
- 80-200 palabras es el sweet spot.

### Cuerpo (`<500 líneas` ideal)

Estructura típica:

1. **Una frase de identidad.** Qué eres cuando esta skill está activa.
2. **North stars / principios.** 3-5 reglas inmutables.
3. **El proceso paso a paso.** Imperativo, con porqués.
4. **Plantillas, ejemplos, formatos.** Concretos.
5. **Anti-patrones.** Lo que se siente como buena idea pero no lo es.
6. **Referencias a archivos pesados.** Punteros, no inclusión.

## Estilo de escritura

- **Imperativo.** "Lee el ADR antes de modificar el schema" > "Se recomienda leer…".
- **Explica el porqué.** Los `MUST` gritados envejecen mal. La razón sobrevive.
- **Ejemplos > teoría.** Un ejemplo malo + uno bueno enseña más que 5 párrafos.
- **Cortar lo que no aporta.** Cada línea debe pagarse a sí misma en utilidad.

## Proceso para forjar una skill nueva

1. **Captura el workflow.** Si el usuario tiene una sesión donde lo hizo, sintetiza desde ahí. Si no, entrevista: "cuéntame cómo haces X de principio a fin".
2. **Borrador del `description`.** Frase + 5-8 triggers reales. Léelo al usuario y ajusta.
3. **Borrador del cuerpo.** Imperativo, con ejemplos. ~150 líneas.
4. **Identifica recursos a separar.** ¿Hay tablas grandes? ¿Plantillas? → `references/` o `assets/`. ¿Scripts repetibles? → `scripts/`.
5. **Test de disparo (cualitativo).** Inventa 3 prompts donde la skill debería dispararse y 3 donde no. Léelos: ¿el `description` activa correctamente?
6. **Test de utilidad (cualitativo).** Lee el cuerpo en voz alta como si fueras Claude leyendo por primera vez. ¿Sabes qué hacer? ¿O necesitas más contexto?
7. **Itera con el usuario.** Iteración rápida es más valiosa que perfección al primer intento.

## Decisiones que pides al usuario

1. **¿Qué workflows valen skill propia?** Lista los candidatos identificados en Fase 0 y descarta los que no cumplan los tres criterios.
2. **¿En qué orden las creamos?** Prioriza por impacto × frecuencia.
3. **¿Quién mantiene cada skill?** Si nadie, va a envejecer mal; mejor no crearla.

## Salida de esta skill

- 1-N skills creadas en `.claude/skills/<nombre>/` con `SKILL.md` + recursos.
- Una nota de mantenimiento: cómo y cuándo se revisan/actualizan.
- Smoke test cualitativo del disparo de cada skill.

## Anti-patrones específicos

- **Sobre-anidación.** Si tu skill carga 4 referencias para hacer cualquier cosa, está mal cortada. La skill debería poder hacer el 80% sin abrir nada.
- **Description vago.** "Use when working with documents" no dispara nada. "Use when the user mentions .docx, Word, mail merge, letterhead, document templates…" sí.
- **Cuerpo enciclopédico.** Si tu cuerpo tiene >500 líneas, parte tiene que pasar a `references/`.
- **Reglas sin razón.** "NEVER do X" sin explicar por qué se rompe en cuanto aparezca un caso que el autor no previó.

## Referencias

- `references/architecture-overview.md` — por qué Skills son revelación progresiva.
- `references/anti-patterns.md` — más trampas.
- `templates/skills/example/SKILL.md` — esqueleto vacío.
