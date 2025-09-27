# MongoDB MCP server

MongoDB MCP for connecting your favorite AI agent to mongodb. This is useful whether for vibe coding or developing an App that uses mongodb, i.e. giving the AI agent a context of the application database.


## Quick start

### 1. clone and install dependencies (use uv)

### 2. add the MCP config to your AI agent set up

```json
{
  "mcpServers": {
    "mongodb-mcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/path-to-your-mcp-server/mongodb-mcp",
        "-m",
        "mongodb_mcp.server"
      ],
      "env": {
        "MONGODB_URL": "mongodb://{user}:{password}@{host}:{port}",
        "DEFAULT_DATABASE": "database name"
      }
    }
  }
}
```
