# Arquitectura general — `nO`, TAOR, Supervisor + Subagentes

Este es el plano técnico que justifica todas las decisiones del Creador de Frameworks Agénticos. Cuando una recomendación de las skills parece arbitraria, casi siempre la respuesta está aquí.

## El bucle maestro `nO`

Claude Code (y por extensión los agentes construidos sobre Agent SDK) opera con un **bucle único de un solo hilo** llamado internamente `nO`. No es un enjambre. No es una orquesta de procesos paralelos. Es un `while` determinista:

```
while (stop_reason == "tool_use"):
  execute(tool)
  observe(result)
  reflect()
```

Cuando el modelo emite una respuesta en texto plano (sin `tool_use`), `stop_reason` pasa a `end_turn` y el loop termina.

**¿Por qué un solo hilo?** Porque maximiza transparencia y depurabilidad. El historial de mensajes es plano, lineal, auditable. La complejidad de los "swarms" multi-agente con coordinación libre no compensa el coste en imprevisibilidad y debugging.

## Patrón TAOR

El loop sigue el ciclo **Think → Act → Observe → Repeat**:

- **Think.** El modelo razona internamente sobre el estado.
- **Act.** Emite una llamada estructurada a una tool (JSON).
- **Observe.** Recibe el `tool_result` y lo integra al contexto.
- **Repeat.** Reevalúa hasta `end_turn`.

Esta es la unidad básica de razonamiento. Todo lo demás (subagentes, hooks, dreaming) está construido alrededor de proteger este loop de ruido.

## La cola asíncrona `h2A`

El usuario puede intervenir **a mitad del loop** sin reiniciar la sesión. Esto se logra con la cola `h2A` (doble búfer): mensajes nuevos del humano se encolan y se inyectan en el siguiente paso de razonamiento. El agente se vuelve un **socio dinámico**, no una caja negra.

Implicación práctica: cuando diseñes flujos, **no asumas que el usuario solo habla al principio**. Las skills deben tolerar y responder bien a correcciones en pleno vuelo.

## Supervisor + Subagentes Especializados

Para tareas complejas que excederían una ventana de contexto, se despliega el patrón jerárquico:

```
                    [ Lead Agent / Supervisor ]
                    (planificación, TodoWrite,
                     descomposición, síntesis)
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
       [ Subagente A ] [ Subagente B ] [ Subagente C ]
       (contexto       (contexto       (contexto
        aislado)        aislado)        aislado)
```

### Reglas operativas

1. **Una rama de subagente activa a la vez.** Claude impone esto: no hay explosión recursiva. El control siempre regresa al hilo principal antes de despachar el siguiente subagente. Si tu diseño quiere "3 subagentes en paralelo", está mal — refactoriza a secuencial.

2. **Contexto aislado por diseño.** Cada subagente recibe **solo el prompt curado** para su tarea. No ve el historial completo de la sesión. Devuelve **solo un resumen ejecutivo**, no su transcripción interna. Esto evita la **putrefacción del contexto (context rot)** en el supervisor.

3. **Especialización por dominio, no por tarea.** "Researcher" (cualquier investigación) compone mejor que "investigador-de-precios-de-stripe". El segundo no escala.

## ¿Por qué importa el aislamiento?

Sin aislamiento, una investigación que leyó 50 archivos de logs **contamina** la memoria del supervisor con 80k tokens de ruido. Con aislamiento, el supervisor recibe `"encontré el patrón X en 3 logs, evidencia en .claude/sessions/abc/findings.md"` — 20 tokens.

El supervisor opera con **menos contexto, mejor curado**. Eso es la diferencia entre un sistema que escala a miles de capacidades y uno que se ahoga.

## Conclusión operativa

Cuando estés diseñando un framework, pregúntate siempre:

- ¿Esto puede ejecutarse en el supervisor sin saturar contexto? → sí, queda en supervisor.
- ¿Esto requiere leer mucho material o ejecutar mucha herramienta? → subagente con contexto aislado.
- ¿Esto es una pieza de expertise reutilizable? → skill cargable.
- ¿Esto es una regla del proyecto que TODO agente debe respetar? → `CLAUDE.md`.

La simplicidad radical es la ventaja competitiva. Resiste la tentación de la complejidad.

---

> Fuente: *Manual Técnico de Desarrollo: Arquitectura y Construcción de Agentes con Claude*; *Arquitectura de Sistemas Agénticos y Colaboración Avanzada en Claude*; *Arquitectura Maestra para Agentes de IA Profesionales*.
