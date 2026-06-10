# Model Context Protocol (MCP)

El **"USB-C" para aplicaciones de IA**. Estandariza cómo los agentes se conectan a fuentes de datos externas, eliminando la necesidad de cablear cada integración a mano.

## Arquitectura Host-Client-Server

```
[ Host (Claude Desktop, Claude Code, Cowork) ]
    │
    │ ─ coordina la conexión
    ▼
[ Client ]
    │
    │ ─ traduce peticiones del agente al protocolo
    ▼
[ Server (Slack, GitHub, Postgres, etc.) ]
    │
    │ ─ expone recursos / tools / prompts
    ▼
[ El sistema externo real ]
```

- **Host:** el entorno donde Claude vive (Desktop, Code, Cowork).
- **Client:** la capa que el Host implementa para conectar a un Server específico.
- **Server:** el conector real al sistema externo. Lo escribes tú (si necesitas uno custom) o usas uno existente.

## Qué expone un MCP Server

Tres tipos de recursos:

1. **Tools.** Funciones que el agente puede llamar. Cada tool tiene su schema JSON, igual que las nativas.
2. **Resources.** Datos leíbles bajo URI (ej. `gdrive://file/abc123`).
3. **Prompts.** Plantillas de prompt reutilizables que el servidor sugiere al cliente.

## Servidores MCP comunes

| Servidor | Repositorio típico | Casos de uso |
|----------|-------------------|--------------|
| GitHub | `@modelcontextprotocol/server-github` | Issues, PRs, repos |
| Slack | `@modelcontextprotocol/server-slack` | Canales, mensajes, threads |
| Google Drive | `@modelcontextprotocol/server-gdrive` | Lectura/escritura de Docs, Sheets |
| Postgres | `@modelcontextprotocol/server-postgres` | Queries SQL |
| Filesystem | `@modelcontextprotocol/server-filesystem` | Acceso extendido a paths |

Hay decenas más, oficiales y de la comunidad.

## MCP Apps (widgets interactivos)

Un MCP Server puede devolver no solo texto, sino una **interfaz visual** que se renderiza en el chat. Casos típicos:

- Un mapa que se mueve y refresca datos al moverse.
- Un formulario rico para capturar input estructurado.
- Un gráfico interactivo (no una tabla).

### Cómo se implementa

Una tool devuelve, además del payload normal, un campo `_meta.ui.resourceUri` apuntando a un recurso `ui://`:

```json
{
  "content": [
    { "type": "text", "text": "Aquí está el mapa de incidencias" }
  ],
  "_meta": {
    "ui": {
      "resourceUri": "ui://incident-map/v1"
    }
  }
}
```

El recurso `ui://incident-map/v1` es un HTML servido por el mismo MCP server, ejecutado en un **iframe sandboxed** con protocolo JSON-RPC sobre `postMessage`.

### Reglas de diseño

- **Usar tokens de Fluent UI**: `var(--colorNeutralForeground1)`, `var(--colorBackgroundCanvas)`, etc. Esto garantiza tema claro/oscuro automático.
- **El widget puede llamar de vuelta al server**: usa `callServerTool` desde la clase `App` de `@modelcontextprotocol/ext-apps` para refrescar datos.
- **No abuses**: si el output cabe bien en markdown, no hagas widget. Los widgets cargan, fallan, y complican debugging.

## Seguridad

- **Credenciales SIEMPRE en env vars**, nunca en `mcps.json` del repo.
- **Principio de menor privilegio**: si solo lees, no des token con `:write`.
- **Sandbox de widgets**: los iframes son sandboxed por default. No accederán a `localStorage` del host ni al DOM exterior.
- **Auditoría**: cada llamada MCP debería pasar por un hook `PostToolUse` que la registre, sobre todo si toca sistemas críticos.

## Cuándo NO usar MCP

- La integración es one-off (la usarás 3 veces y nunca más) → script bash directo es más simple.
- El sistema ya tiene un SDK Python/Node maduro y solo lo usas localmente → invocarlo desde el agente con `bash` o un script puede ser suficiente.
- El riesgo de exposición supera el beneficio → no expongas el sistema a un agente automatizado, déjalo al humano.

## Configuración en el proyecto

`.claude/mcps.json`:

```json
{
  "servers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"
      }
    },
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "POSTGRES_CONNECTION_STRING": "${DATABASE_URL_READONLY}"
      }
    }
  }
}
```

Las env vars se resuelven en runtime, no se commitean.

---

> Fuente: *Arquitectura de Sistemas Agénticos y Colaboración Avanzada en Claude* (sección 5); *Manual Técnico* (sección 4 + MCP Apps).
