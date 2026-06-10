# Human-in-the-Loop (HITL) y Clasificador YOLO

La autonomía operativa de un agente debe equilibrarse con **control humano robusto**. Sin gates de aprobación, un agente con permisos amplios puede hacer daño rápido. El sistema HITL + clasificador YOLO es cómo se balancea.

## El problema

Si un agente pide aprobación humana para **cada** acción, es inutilizable: el humano se convierte en cuello de botella.

Si un agente actúa **sin** aprobación nunca, puede ejecutar acciones destructivas que el humano no habría autorizado.

La solución: **escalada por excepción** + **clasificación automática**.

## Clasificador YOLO

Un sub-modelo evalúa **cada llamada a tool** en tiempo real y la clasifica:

| Nivel | Significado | Acción |
|-------|-------------|--------|
| **Auto-safe** | Acción intrínsecamente segura (lectura, búsqueda) | Ejecuta sin preguntar |
| **Auto-with-log** | Acción que cambia estado local reversible | Ejecuta, registra en audit log |
| **Confirm** | Acción con impacto medio (write a file, run test) | Una sola confirmación, luego batch similar |
| **Hard-stop** | Acción crítica (deploy, delete, send to prod) | Confirmación humana **explícita** cada vez |

El clasificador YOLO mira la tool + sus parámetros + el contexto y elige el nivel. No es perfecto, por eso se complementa con permisos estáticos.

## Permisos estáticos (allow/deny)

Encima del clasificador, hay reglas hard-coded por proyecto:

```json
{
  "deny": [
    "rm -rf",
    "DROP TABLE",
    "git push --force origin main",
    "vercel --prod"
  ],
  "always_confirm": [
    "git push",
    "npm publish",
    "kubectl delete"
  ],
  "auto_allow_in_branch_feat/*": [
    "git commit",
    "git push origin feat/*"
  ]
}
```

Si una acción cae en `deny`, el agente **no la ejecuta** ni con confirmación humana — debe escalar y reformular.

## Escalada por excepción

Patrón: el agente opera autónomo hasta que detecta una de:

- **Incertidumbre sobre el output**: el modelo no tiene confianza alta en la decisión.
- **Conflicto entre requisitos**: el usuario pidió X pero `CLAUDE.md` dice Y.
- **Acción clasificada `Confirm` o `Hard-stop`**.
- **Múltiples fallos** de la misma tool en un turno (probable bug, no error transitorio).

En estos casos, el agente **se detiene** y pide aclaración al humano antes de continuar.

## Sanitización técnica (parte del HITL automático)

Algunos patrones se bloquean **antes** del clasificador, en el hook `PreToolUse`:

### Bash sanitization
Bloquear:
- `$(...)` y backticks `` `...` ``: permiten ejecución arbitraria oculta.
- `curl ... | sh` / `wget ... | bash`: ejecución de código remoto sin verificar.
- `rm -rf /`, `rm -rf ~`: destrucción masiva.
- Escritura en `/etc`, `/usr`, `/bin`: cambios al sistema.

### Filesystem
- Bloquear escritura fuera del CWD del proyecto salvo allow-list explícito.

### Secrets
- Bloquear lectura de archivos típicos de credenciales (`~/.ssh/`, `~/.aws/`, `.env`) salvo permiso explícito por sesión.

## Métricas de autonomía

Para saber si tu HITL está bien calibrado:

- **Tasa de auto-aprobación.** % de acciones que el agente resuelve sin intervenir humano. Si <50%, demasiados gates. Si >95%, probable gate insuficiente.
- **Puntuación de autonomía.** Tiempo medio entre escalado humano. Si <2 min, el agente no está trabajando solo. Si >2h, probablemente no detecta cuando debería escalar.
- **Tasa de incidentes.** Acciones que pasaron sin gate pero después se revertieron. Objetivo: <1%.

## Configuración inicial recomendada

Para un proyecto nuevo:

- Empezar **conservador**: muchos gates, alta tasa de confirmación.
- Después de 2-4 semanas, revisar logs: qué se confirmó siempre que sí → relajar gate.
- Iterar hasta encontrar el balance.

**No al revés.** Si empiezas permisivo y pasa algo, ya pasó. Restringir es siempre fácil; revertir daño no.

## Integración con `CLAUDE.md`

Las reglas inviolables de `CLAUDE.md` deben tener su contraparte en hooks. Ejemplo:

- Regla en `CLAUDE.md`: "Nunca commitear directamente a `main`."
- Hook correspondiente: `PreToolUse` que bloquea `git commit` y `git push` cuando `current_branch == main`.

Si la regla está en `CLAUDE.md` pero no hay hook, depende del agente acordarse. Si está el hook pero no la regla, el agente no entiende **por qué** está bloqueado. Las dos van juntas.

---

> Fuente: *Manual Técnico de Desarrollo* (sección 7); *Arquitectura de Sistemas Agénticos* (sección 6).
