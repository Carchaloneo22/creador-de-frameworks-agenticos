# Claude Dreaming (autoDream)

Proceso en **segundo plano** que consolida aprendizaje. Transforma transcripciones ruidosas en conocimiento de alta señal.

## Por qué existe

Un agente sin Dreaming es un agente con amnesia: repite los mismos errores, olvida las preferencias del usuario, no extrae patrones de su propia historia. En el assistant legal *Harvey*, activar Dreaming **multiplicó la tasa de éxito por 6x** en tareas complejas. Es la diferencia entre un sistema que mejora con el uso y uno que se estanca.

## El pipeline

```
.claude/sessions/<id>/notes.md (capa 5)
    │
    │ ─ run periódico (default: nightly)
    ▼
1. Recolección de logs
   - Lee hasta 100 transcripciones recientes
   - Filtra por relevancia (no procesa sesiones triviales)
    │
    ▼
2. Detección de patrones
   - Errores recurrentes
   - Atajos que funcionaron
   - Preferencias del usuario que se repiten
   - Decisiones técnicas que se tomaron y aguantaron
    │
    ▼
3. Reestructuración
   - Fusiona notas duplicadas
   - Elimina entradas obsoletas
   - Compara con MEMORY.md actual y resuelve conflictos
    │
    ▼
4. Validación
   - Escribe "meta-razonamiento" explicando POR QUÉ cada patrón
   - Si hay duda, lo deja en .claude/dreaming/insights/<topic>.md
     y no toca MEMORY.md hasta humano apruebe
    │
    ▼
MEMORY.md actualizado (capa 6)
```

## Qué se considera "patrón" digno de consolidar

- **Frecuencia.** Aparece en ≥3 sesiones distintas.
- **Impacto.** Cambia la decisión o el output del agente.
- **Estabilidad.** No es solo una preferencia del momento — se mantiene.

Lo que **no** vale consolidar:
- Detalles de implementación de una feature específica (eso es ADR, no MEMORY).
- Estado transitorio del proyecto ("el sprint X tenía Y open").
- Información sensible.

## Configuración

En `.claude/dreaming/config.json`:

```json
{
  "enabled": true,
  "schedule": "nightly",
  "max_sessions_per_run": 100,
  "min_pattern_frequency": 3,
  "auto_apply_to_memory": false,
  "human_approval_required_for": ["new_rules", "deletion"]
}
```

**Recomendación:** empieza con `auto_apply_to_memory: false`. El humano revisa los insights, aprueba o descarta. Cuando confíes en el sistema (después de ~1 mes), puedes activar auto-apply para casos no-críticos.

## Cómo se relaciona con `CLAUDE.md`

Dreaming **nunca escribe en `CLAUDE.md`**. Solo en `MEMORY.md` y `.claude/dreaming/insights/`. La promoción de patrón consolidado a regla del proyecto es **siempre humana**, vía PR.

Por qué: `CLAUDE.md` es la constitución. Cambios ahí afectan a todos los subagentes y a las sesiones futuras. Demasiado importante para automatizar.

## Cuándo no usar Dreaming

- Proyectos muy nuevos (< 10 sesiones). Sin volumen no hay patrón.
- Proyectos donde el usuario cambia mucho de stack/dominio (el patrón se queda obsoleto rápido).
- Proyectos con compliance estricto donde la "memoria del agente" plantea problemas legales.

## Inicialización sin Dreaming automático

Si todavía no quieres montar el job background, puedes operar en **modo manual**:
- Al cerrar cada sesión, el supervisor te pregunta: "¿algo de esta sesión vale para `MEMORY.md`?".
- Tú decides y editas a mano.
- Cuando el ruido sea demasiado, activa Dreaming automático.

---

> Fuente: *Arquitectura de Sistemas Agénticos y Colaboración Avanzada en Claude*; *Manual Técnico de Desarrollo* (sección Dreaming + Harvey case study).
