# El Modelo del Queso Suizo — Evaluación en capas

Una sola capa de validación falla. Tres capas superpuestas, cada una con sus propios "agujeros", cubren los huecos de las otras. La metáfora viene de la seguridad operacional: ninguna capa es perfecta, pero el queso completo es difícil de atravesar.

## Las 3 capas

### Capa 1 — Pruebas Unitarias Deterministas

Verifican **efectos secundarios objetivos**. ¿Existe el archivo? ¿La query devuelve el conteo esperado? ¿El JSON es parseable?

- **Fortaleza:** rápida, automatizable, sin ambigüedad.
- **Debilidad:** no captura semántica. Un archivo puede existir con contenido equivocado.

```python
assert Path("CLAUDE.md").exists()
assert json.loads(Path("plugin.json").read_text())
assert frontmatter.has_field(skill_path, "name")
```

### Capa 2 — Aserciones de Estado

Verifican **integridad del sistema post-acción**. Las invariantes que deberían mantenerse después del trabajo del agente.

- **Fortaleza:** captura corrupciones que la capa 1 no ve (links rotos, credenciales filtradas, placeholders colgando).
- **Debilidad:** todavía no captura calidad cualitativa.

```python
# integridad de referencias
for skill in skills:
    for ref in extract_references(skill):
        assert Path(ref).exists(), f"Referencia rota en {skill}: {ref}"

# higiene de secrets
for f in critical_files:
    content = f.read_text()
    assert not re.search(r"sk-[A-Za-z0-9]{20}", content)
    assert not re.search(r"AKIA[0-9A-Z]{16}", content)

# no placeholders sin rellenar
for f in critical_files:
    assert "TODO" not in f.read_text()
    assert "<PLACEHOLDER>" not in f.read_text()
```

### Capa 3 — LLM-as-a-judge

Verifica **calidad cualitativa**: coherencia, claridad, adherencia a la estrategia.

- **Fortaleza:** captura cosas que ningún test automatizado puede (¿este `CLAUDE.md` es legible? ¿las skills se entienden? ¿hay solape semántico entre dos agentes?).
- **Debilidad:** subjetivo, más caro, puede tener falsos positivos.

Cómo se hace:
- Tomar el output (skill, agente, CLAUDE.md).
- Dárselo a un modelo evaluador con un rubric concreto.
- Recibir clasificación + evidencia.

Rubrics típicos:
- **Claridad:** "¿alguien nuevo entendería esto en una lectura?" → Sí/No + cita
- **Especificidad:** "¿las reglas tienen el porqué junto al qué?" → Sí/No + cita
- **No solape:** "¿esta skill cubre territorio que otra ya cubre?" → ID de la otra skill + diff

## Por qué TRES capas, no una

Una sola capa siempre tiene agujeros:

- Solo deterministas → mides existencia, no calidad.
- Solo aserciones de estado → mides integridad, no semántica.
- Solo LLM-as-judge → caro, no captura fallos obvios y baratos.

**Las tres en conjunto**: si algo se cuela por la 1, la 2 lo agarra. Si se cuela por la 2, la 3 lo agarra. La intersección de los "agujeros" es muy pequeña.

## Orden de ejecución

Siempre **de barata a cara**: capa 1 → capa 2 → capa 3.

- Si la capa 1 falla, no tiene sentido ejecutar la 2 ni la 3 (corrige primero).
- Si la capa 1 pasa pero la 2 falla, no tiene sentido ejecutar la 3.

Esto ahorra tiempo y costo.

## Cuándo aplicar

- **Antes de empaquetar** un plugin / framework (es lo que hace `framework-reviewer`).
- **Antes de mergear** un PR significativo.
- **Después de un refactor** que tocó muchos archivos.
- **En CI** para todos los archivos del framework (capas 1 y 2; capa 3 solo en PRs grandes por costo).

## Severidades

Cada hallazgo se clasifica:

- **Blocker.** No puede empaquetarse / mergearse hasta arreglar.
- **Major.** Debería arreglarse pero no bloquea. Tracking en issue.
- **Minor.** Vale la pena arreglar cuando se toque ese archivo.
- **Nit.** Preferencia, no error. Opcional.

El reviewer **no decide** acciones; reporta. La decisión la toma el supervisor (y el humano).

---

> Fuente: *Manual Técnico de Desarrollo* (sección 7, evaluación de fiabilidad).
