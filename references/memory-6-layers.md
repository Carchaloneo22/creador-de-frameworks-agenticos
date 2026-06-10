# Memoria de 6 capas

Anthropic estandariza la gestión de memoria de un agente en 6 capas, de volátil a permanente. Cada capa tiene su propia función, su propia política de actualización, y reglas claras de promoción a la siguiente.

## Las capas en detalle

### Capa 1 — Ventana activa
La RAM del modelo durante una sesión. Lo que está en el `messages[]` ahora mismo. Decae cuando termina el turno.

**No se configura.** El modelo la gestiona internamente.

### Capa 2 — Caché de prompts
Optimización de latencia y costo. Anthropic cachea el prefijo del system prompt y mensajes anteriores. Cuanto más estable sea el prefijo, más cache hit.

**Cómo se influye:** poner contenido **volátil** (timestamps, branch actual, estado de git) al **final** del último mensaje del usuario, dentro de tags `<system-reminder>`. Eso evita invalidar la caché del prefijo.

```
[system prompt — ESTABLE — cacheado]
[mensajes históricos — ESTABLES — cacheados]
[mensaje del usuario]
<system-reminder>fecha: 2026-05-15; branch: feat/auth</system-reminder>
```

### Capa 3 — Project Memory (`CLAUDE.md`)
La constitución del proyecto. Reglas, contexto, estándares. Persistente, versionada en git, editada por humanos.

**Reglas:**
- Máximo ~250 líneas. Más es ruido.
- Solo info que aplica al **proyecto entero**, no a tareas específicas.
- Si una skill puede contenerlo, va en skill, no aquí.

### Capa 4 — Almacenamiento de archivos
ADRs, glosario, runbooks, datos estructurados que el agente consulta como referencia. Vive en `.claude/data/`.

**Diferencia clave con capa 3:** la capa 3 es **lo que TODO agente lee siempre**; la capa 4 es **lo que un agente lee cuando lo necesita**. La capa 4 es bajo demanda.

### Capa 5 — Notas de sesión
Por cada sesión, el supervisor escribe en `.claude/sessions/<timestamp>/notes.md` un resumen de:
- Lo que se hizo (acciones concretas).
- Lo que falló (errores, dead ends, intentos descartados).
- Lo que queda abierto (cosas para la próxima vez).

**Retención por default:** 90 días. Después, el proceso de Dreaming destila lo importante en la capa 6 y los originales se eliminan.

### Capa 6 — Memoria evolutiva (`MEMORY.md`)
Lo que el sistema **aprende sobre sí mismo y sobre el usuario**. Patrones recurrentes consolidados por Claude Dreaming.

**Reglas:**
- No se edita a mano (salvo el seed inicial).
- Cada destilación de Dreaming también **poda** entradas obsoletas o duplicadas.
- Promoción a `CLAUDE.md` requiere humano + PR.

## Reglas de promoción entre capas

Estas son las que mucha gente se salta y por eso su "memoria" se vuelve un vertedero.

```
Sesión activa (capa 1)
    │
    │ al cerrar sesión, el supervisor destila
    ▼
Notas de sesión (capa 5)
    │
    │ Claude Dreaming agrupa N sesiones y detecta patrones
    ▼
Memoria evolutiva (capa 6, MEMORY.md)
    │
    │ humano promueve patrón consolidado a regla
    ▼
Project Memory (capa 3, CLAUDE.md)
```

## Anti-patrones comunes

- **Crecimiento sin podar.** `MEMORY.md` que solo agrega, nunca elimina. → cada Dreaming run debe podar.
- **Confundir capa 3 con capa 4.** Poner el glosario entero en `CLAUDE.md` lo infla. → glosario va en `.claude/data/glossary.md`.
- **Sesiones eternas.** Si nunca rotas las notas de sesión, el directorio se vuelve inutilizable. → política de 90 días + destilar.
- **Persistir secretos.** Credenciales en `MEMORY.md` (o cualquier capa persistente). → hook `PreToolUse` que filtra.

## Lectura del agente al inicio de sesión

Un supervisor bien configurado lee, en este orden:

1. `CLAUDE.md` (capa 3).
2. `MEMORY.md` (capa 6, solo secciones relevantes a la tarea actual).
3. `.claude/data/glossary.md` (capa 4, solo si la tarea menciona términos del dominio).
4. Notas de la última sesión (`.claude/sessions/<latest>/notes.md`) (capa 5).

Nunca lee todo el árbol. Eso es context rot esperando.

---

> Fuente: *Arquitectura de Sistemas Agénticos y Colaboración Avanzada en Claude*; *Manual Técnico de Desarrollo*.
