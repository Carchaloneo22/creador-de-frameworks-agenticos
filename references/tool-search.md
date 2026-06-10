# Tool Search — Búsqueda semántica de herramientas

Cuando un agente necesita acceso a **muchas** herramientas (>100), cargarlas todas estáticamente en el system prompt es contraproducente. Saturas la ventana, aumentas latencia, subes costos, y dificultas que el modelo encuentre la tool correcta.

La solución: dar al agente una **meta-tool de búsqueda** (`tool_search`) y un índice vectorial.

## El problema cuantificado

- Cada definición de tool ocupa 50-300 tokens en el prompt.
- 100 tools = 5k-30k tokens **antes** de empezar la conversación.
- Más tools = más distracción: el modelo elige peor entre 100 opciones que entre 10.
- Más prompt fijo = más coste por inferencia, multiplicado por cada turno.

## Cómo funciona

```
[ Tool catalog completo, fuera de contexto ]
    │
    │ ─ embeddings precalculados
    ▼
[ Vector store ]
    ▲
    │ ─ tool_search("necesito enviar mensaje a Slack")
[ Agente con solo `tool_search` + 5-10 tools de uso frecuente ]
    │
    │ ─ retorna top-K tools relevantes
    ▼
[ Agente las usa en el turno actual ]
```

El agente arranca con un **prompt pequeño** (solo `tool_search` + algunas tools básicas), y descubre herramientas conforme las necesita. Cuando termina la tarea, esas tools "descubiertas" no quedan en cache para el siguiente turno — solo se cargan bajo demanda.

## Reducción de contexto

Anthropic reporta que esta técnica reduce el **contexto inicial en >90%** comparado con cargar todas las tools.

## Cuándo aplica

- Plugin con **muchas integraciones** (MCPs, skills, tools custom).
- Frameworks donde la tarea típica solo usa 3-5 tools de un catálogo de 50+.
- Despliegues compartidos donde diferentes usuarios necesitan diferentes subconjuntos.

## Cuándo NO aplica

- Proyecto pequeño con <15 tools — los embeddings + el round-trip extra no compensan.
- Tarea que necesita TODAS las tools al mismo tiempo (raro, pero existe).
- Latencia ultra-crítica (cada `tool_search` añade ~200-500 ms).

## Implementación simplificada

En `.claude/tool-search.json`:

```json
{
  "enabled": true,
  "index_path": ".claude/tool-search/index.bin",
  "top_k": 5,
  "embedding_model": "voyage-large-2",
  "always_loaded_tools": [
    "read",
    "write",
    "grep",
    "todo"
  ]
}
```

Y el agente recibe `tool_search` como una de sus tools nativas. Cuando lo invoca con `tool_search("query")`, el sistema:

1. Embeddéa la query.
2. Busca top-K tools por similitud en el índice.
3. Inyecta sus definiciones JSON en el siguiente turno.

## Relación con Skills

Skills y tool_search son ortogonales pero complementarios:

- **Skills** son **manuales operativos** (texto), no tools (funciones).
- **Tools** son **funciones invocables**.
- Una skill puede recomendar usar ciertas tools que el agente descubre vía `tool_search`.

Ambos usan **revelación progresiva** como mecanismo:
- Skills: metadata (~100 tokens) → cuerpo completo si se dispara.
- Tools: nombre (vía `tool_search`) → schema completo si se invoca.

---

> Fuente: *Arquitectura Maestra para Agentes de IA Profesionales* (sección 3, soluciones de arquitectura).
