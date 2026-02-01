"""LangChain Agent that connects to the MCP server using ChatAnthropic.

This is a boilerplate project for building AI agents with:
- FastMCP server for tool definitions (HTTP transport)
- LangChain agent with ChatAnthropic
- Configurable model settings via environment variables

Prerequisites:
    1. Copy .env.sample to .env and fill in your values
    2. Start the MCP server: uv run mcp_server.py
    3. Run the agent: uv run main.py
"""

import asyncio
import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain.agents import create_agent
from langchain.tools import load_mcp_tools

# Load environment variables from .env file
load_dotenv()


def get_model() -> ChatAnthropic:
    """Initialize and return the ChatAnthropic model with environment configuration."""
    model_name = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    base_url = os.getenv("ANTHROPIC_BASE_URL")  # None uses default
    api_key = os.getenv("ANTHROPIC_API_KEY")
    temperature = float(os.getenv("ANTHROPIC_TEMPERATURE", "0.1"))
    max_tokens = int(os.getenv("ANTHROPIC_MAX_TOKENS", "1024"))

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is required")

    model_kwargs = {
        "model": model_name,
        "api_key": api_key,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    # Only add base_url if explicitly set
    if base_url:
        model_kwargs["base_url"] = base_url

    return ChatAnthropic(**model_kwargs)


async def main():
    # Get MCP server URL from environment
    mcp_server_url = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8001/mcp")

    # Initialize ChatAnthropic model
    model = get_model()

    # Load tools from MCP server via HTTP
    print(f"Connecting to MCP server at: {mcp_server_url}")
    mcp_tools = await load_mcp_tools(mcp_server_url)
    print(f"Loaded {len(mcp_tools)} tools from MCP server")

    # Static system prompt
    system_prompt = "You are a helpful assistant with access to search, weather, time, and calculation tools. Use them to answer user questions accurately."

    # Create agent with MCP tools
    agent = create_agent(
        model=model,
        tools=mcp_tools,
        system_prompt=system_prompt,
    )

    # Interactive loop
    print("=" * 60)
    print("Agent with MCP Tools (ChatAnthropic)")
    print(f"Model: {os.getenv('ANTHROPIC_MODEL', 'claude-sonnet-4-20250514')}")
    print("=" * 60)
    print("Type your message and press Enter. Type 'exit' or 'quit' to stop.")
    print("=" * 60)

    # Maintain conversation history
    messages = []

    while True:
        try:
            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "q"):
                print("Goodbye!")
                break

            if user_input.lower() == "clear":
                messages = []
                print("Conversation cleared.")
                continue

            # Add user message to history
            messages.append({"role": "user", "content": user_input})

            # Invoke agent with full conversation history
            result = agent.invoke({"messages": messages})

            # Get the assistant's response
            assistant_message = result["messages"][-1]
            print(f"\nAssistant: {assistant_message.content}")

            # Update messages with the full conversation from result
            messages = [
                {"role": m.type if hasattr(m, "type") else m["role"], "content": m.content if hasattr(m, "content") else m["content"]}
                for m in result["messages"]
                if hasattr(m, "type") and m.type in ("human", "ai") or isinstance(m, dict) and m.get("role") in ("user", "assistant")
            ]

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            continue


if __name__ == "__main__":
    asyncio.run(main())
