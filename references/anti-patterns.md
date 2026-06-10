# Anti-patrones — Trampas comunes al construir frameworks agénticos

Cada uno con su síntoma, su coste y el rescate. Si te encuentras haciendo alguno, hay tiempo de salir.

## 1. El "enjambre descontrolado"

**Síntoma:** diseño con 8 subagentes hablando entre sí, sin jerarquía clara, todos pueden invocar a todos.

**Coste:** debugging imposible. Cuando algo falla, no sabes en qué hilo. Context rot generalizado.

**Rescate:** vuelve al patrón Supervisor + Subagentes. **Una rama activa a la vez**. Si el supervisor "tiene mucho que hacer", refactoriza sus tareas, no le añadas pares.

## 2. El `CLAUDE.md` enciclopédico

**Síntoma:** `CLAUDE.md` de 1.200 líneas con todo el manual del proyecto, la doc del API, ejemplos de código, etc.

**Coste:** cada sesión de Claude paga el costo de procesar 1.200 líneas que en el 90% de los casos no necesita. Se ralentiza, se distrae, deja de leer al detalle.

**Rescate:** `CLAUDE.md` ≤ 250 líneas. Lo demás:
- Guías largas → skills cargables.
- Ejemplos de código → ADRs o docs.
- Glosario → `.claude/data/glossary.md`.

## 3. Skills con `description` decorativo

**Síntoma:** `description: "Skill for working with documents"`.

**Coste:** Claude no la dispara cuando debería. La skill nunca se usa, se vuelve dead code.

**Rescate:** description con **5-8 triggers concretos**, en lenguaje real. Sé "pushy" — Claude tiende a sub-disparar. Ejemplo:
```
Use when the user mentions .docx, Word documents, mail merge, letterhead, document templates, "create a memo", "redacta una carta", or any task that ends with a Word file. Use even when the user doesn't explicitly say "document".
```

## 4. Agentes que invaden territorio

**Síntoma:** "researcher" que también edita archivos. "coder" que también hace deploys. "tester" que modifica producción para que pasen tests.

**Coste:** cuando algo sale mal, no sabes quién lo hizo. Los "NO debe" están para eso.

**Rescate:** los **límites son tan importantes como el rol**. Cada agent.md debe tener su sección "Límites" con casos específicos de qué no hace y qué escala al supervisor.

## 5. MUSTs sin porqué

**Síntoma:** `CLAUDE.md` lleno de `ALWAYS USE TYPESCRIPT`, `NEVER MUTATE STATE`, sin explicar.

**Coste:** la regla se obedece mientras no hay conflicto. En cuanto aparece un caso edge que el autor no previó, el modelo decide mal porque no entiende el porqué. Las MUSTs envejecen, los porqués sobreviven.

**Rescate:** cada regla con su razón en una línea:
```
- Nunca usar `any` — perdemos refactoring seguro y la regresión silenciosa es cara.
```

## 6. Memoria que solo agrega

**Síntoma:** `MEMORY.md` crece cada Dreaming, nunca se poda. Entradas obsoletas, duplicadas, contradictorias.

**Coste:** el agente pierde tiempo leyendo cosas que ya no aplican. Peor: aplica un patrón viejo a un caso nuevo y lo rompe.

**Rescate:** cada pasada de Dreaming **poda**:
- Entradas que no aparecieron en las últimas 20 sesiones.
- Patrones que se contradicen con uno más reciente.
- Notas sobre features que ya fueron eliminadas.

## 7. Hooks como sugerencia

**Síntoma:** hooks que loguean pero no bloquean. "Avisamos al usuario que esto es peligroso, pero ejecutamos igual."

**Coste:** la advertencia se ignora. Pasa el daño.

**Rescate:** los hooks son **gates**, no flags. Si vale la pena avisar, vale la pena bloquear hasta que el usuario confirme. Si no, no es hook — es comentario.

## 8. Credenciales en `mcps.json`

**Síntoma:** `"GITHUB_TOKEN": "ghp_abc123def456..."` directamente en el archivo committeado.

**Coste:** un git push hace pública la credencial. Rotación urgente, posiblemente brecha.

**Rescate:** **siempre env vars**: `"GITHUB_TOKEN": "${GITHUB_TOKEN_FOR_CLAUDE}"`. El `.env` (con los valores reales) está en `.gitignore`. El `.env.example` (con nombres y descripciones) sí va al repo.

## 9. Subagentes que devuelven transcripciones

**Síntoma:** un subagente termina su tarea y devuelve al supervisor toda su cadena de razonamiento, archivos leídos, etc.

**Coste:** el aislamiento de contexto se rompe. El supervisor recibe 50k tokens de ruido. Context rot inmediato.

**Rescate:** subagentes devuelven **resumen ejecutivo**, no transcripción. Pattern:
- `findings`: 5-10 bullets.
- `decisions`: 1-3 líneas.
- `next steps`: opcional.
- `evidence path`: ruta a `.claude/sessions/<id>/findings.md` si hace falta auditoría.

## 10. "Vamos a empezar simple… con 12 agentes"

**Síntoma:** "primera versión" del framework con un agente por cada idea que se le ocurrió al equipo.

**Coste:** mantenimiento brutal. 11 agentes que no se usan distraen tanto como los que sí.

**Rescate:** **YAGNI también aplica aquí**. Empieza con 2-3 que respondan a workflows que **ya están ocurriendo**. Añade el cuarto cuando la ausencia duela.

## 11. Skills genéricas vs skills del proyecto

**Síntoma:** una skill `"general best practices for python"` que dice cosas que cualquier Claude ya sabe.

**Coste:** se carga, contamina, no aporta.

**Rescate:** las skills útiles son **del dominio** ("cómo hacemos releases en este repo", "el formato de incident reports de nuestra empresa"). Si tu skill podría aplicar a cualquier proyecto, probablemente no necesita ser skill.

## 12. Documentación que mira para dentro

**Síntoma:** un README que solo entiende quien escribió el plugin.

**Coste:** nuevos colaboradores (humanos o subagentes) pierden 1 hora en lo que debería ser 5 minutos.

**Rescate:** lee tu propio README como si nunca lo hubieras visto. ¿Sabes cómo instalar? ¿Qué hace cada skill? ¿A dónde escalar si algo falla? Si dudas, reescríbelo.

---

> Reglas generales: simple > clever, fragmentar > acumular, explicar > mandar, podar > expandir, una rama activa > paralelismo, env vars > hardcoded.
