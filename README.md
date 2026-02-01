# AgentOps

A boilerplate project for building AI agents with LangChain, FastMCP, and Chainlit.

## Features

- **FastMCP Server**: HTTP-based MCP server exposing tools (search, calculate, weather, time)
- **LangChain Agent**: Agent powered by ChatAnthropic that consumes MCP tools
- **Chainlit Web UI**: Beautiful chat interface for interacting with the agent
- **CLI Mode**: Terminal-based interactive chat
- **Configurable**: All model settings controllable via environment variables

## Quick Start

### 1. Install Dependencies

```bash
uv sync
```

### 2. Configure Environment

Copy the sample environment file and add your API key:

```bash
cp .env.sample .env
```

Edit `.env` and set your Anthropic API key:

```env
ANTHROPIC_API_KEY=your-api-key-here
```

### 3. Start the MCP Server

In a terminal, run:

```bash
uv run mcp_server.py
```

The server will start at `http://127.0.0.1:8001` by default.

### 4. Run the Agent

**Option A: Web UI (Chainlit)**

```bash
chainlit run app.py -w
```

Open http://localhost:8000 in your browser.

**Option B: Terminal CLI**

```bash
uv run main.py
```

## Configuration

All configuration is done via environment variables. See [.env.sample](.env.sample) for all options.

### Anthropic Model Settings

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key (required) | - |
| `ANTHROPIC_MODEL` | Model to use | `claude-sonnet-4-20250514` |
| `ANTHROPIC_BASE_URL` | Custom API endpoint (optional) | Anthropic default |
| `ANTHROPIC_TEMPERATURE` | Response randomness (0.0-1.0) | `0.1` |
| `ANTHROPIC_MAX_TOKENS` | Max response tokens | `1024` |

### MCP Server Settings

| Variable | Description | Default |
|----------|-------------|---------|
| `MCP_SERVER_NAME` | Server identifier | `AgentOpsServer` |
| `MCP_SERVER_HOST` | Host to bind | `127.0.0.1` |
| `MCP_SERVER_PORT` | Port to listen on | `8001` |
| `MCP_SERVER_URL` | Full URL for agent connection | `http://127.0.0.1:8001/mcp` |

## Project Structure

```
AgentOps/
├── app.py            # Chainlit web UI
├── main.py           # CLI agent (terminal interface)
├── mcp_server.py     # FastMCP server with tool definitions
├── pyproject.toml    # Project dependencies
├── .env.sample       # Environment configuration template
└── README.md         # This file
```

## Available Tools

The MCP server exposes these tools:

| Tool | Description |
|------|-------------|
| `search` | Search for information on a topic |
| `calculate` | Evaluate mathematical expressions |
| `get_weather` | Get weather for a location |
| `get_time` | Get current time in a timezone |

## Extending the Project

### Adding New Tools

Add tools to `mcp_server.py`:

```python
@mcp.tool
def my_new_tool(param: str) -> str:
    """Description of what this tool does.
    
    Args:
        param: Description of the parameter
    """
    return f"Result for {param}"
```

### Using Different Models

Update `.env`:

```env
ANTHROPIC_MODEL=claude-opus-4-5-20251101
```

### Using a Proxy/Custom Endpoint

```env
ANTHROPIC_BASE_URL=https://your-proxy.example.com/v1
```

## License

MIT