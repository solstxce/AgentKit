"""MCP Server with HTTP transport using FastMCP.

This server exposes tools that can be consumed by LangChain agents
or any MCP-compatible client.

Run with: uv run mcp_server.py
"""

import os

from dotenv import load_dotenv
from fastmcp import FastMCP

# Load environment variables from .env file
load_dotenv()

# Server configuration from environment
SERVER_NAME = os.getenv("MCP_SERVER_NAME", "AgentOpsServer")
SERVER_HOST = os.getenv("MCP_SERVER_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("MCP_SERVER_PORT", "8001"))

mcp = FastMCP(
    name=SERVER_NAME,
    instructions="""
        This server provides utility tools for data operations.
        Use the available tools to search, calculate, and get information.
    """,
)


@mcp.tool
def search(query: str) -> str:
    """Search for information on a given topic.

    Args:
        query: The search query to look up
    """
    return f"Search results for '{query}': Found 3 relevant articles about {query}."


@mcp.tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression.

    Args:
        expression: A mathematical expression to evaluate (e.g., '2 + 2', '10 * 5')
    """
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error evaluating expression: {e}"


@mcp.tool
def get_weather(location: str) -> str:
    """Get current weather information for a location.

    Args:
        location: City name or location to get weather for
    """
    # Simulated weather data
    return f"Weather in {location}: Sunny, 72°F (22°C), Humidity: 45%"


@mcp.tool
def get_time(timezone: str = "UTC") -> str:
    """Get the current time in a specified timezone.

    Args:
        timezone: Timezone name (default: UTC)
    """
    from datetime import datetime

    return f"Current time in {timezone}: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"


if __name__ == "__main__":
    # Run with HTTP transport
    print(f"Starting MCP server '{SERVER_NAME}' at http://{SERVER_HOST}:{SERVER_PORT}")
    mcp.run(transport="http", host=SERVER_HOST, port=SERVER_PORT)
