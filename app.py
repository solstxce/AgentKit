"""Chainlit Web UI for the LangChain Agent with MCP tools.

This provides a web-based chat interface using Chainlit.

Prerequisites:
    1. Copy .env.sample to .env and fill in your values
    2. Start the MCP server: uv run mcp_server.py
    3. Run the web UI: chainlit run app.py -w

The UI will be available at http://localhost:8000
"""

import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_core.runnables import RunnableConfig

import chainlit as cl

# Load environment variables from .env file
load_dotenv()

# Static system prompt
SYSTEM_PROMPT = "You are a helpful assistant with access to search, weather, time, and calculation tools. Use them to answer user questions accurately."


def get_model() -> ChatAnthropic:
    """Initialize and return the ChatAnthropic model with environment configuration."""
    model_name = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    base_url = os.getenv("ANTHROPIC_BASE_URL")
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

    if base_url:
        model_kwargs["base_url"] = base_url

    return ChatAnthropic(**model_kwargs)


@cl.on_chat_start
async def on_chat_start():
    """Initialize the agent when a new chat session starts."""
    # Get MCP server URL from environment
    mcp_server_url = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8001/mcp")

    # Send initial status message
    msg = cl.Message(content="Connecting to MCP server...")
    await msg.send()

    try:
        # Initialize model
        model = get_model()

        # Create MCP client and load tools
        mcp_client = MultiServerMCPClient(
            {
                "tools": {
                    "url": mcp_server_url,
                    "transport": "streamable_http",
                }
            }
        )
        mcp_tools = await mcp_client.get_tools()

        # Create agent with MCP tools
        agent = create_react_agent(
            model=model,
            tools=mcp_tools,
            prompt=SYSTEM_PROMPT,
        )

        # Store agent, client, and message history in session
        cl.user_session.set("agent", agent)
        cl.user_session.set("mcp_client", mcp_client)
        cl.user_session.set("messages", [])

        # Update status message
        msg.content = f"✅ Connected! Loaded {len(mcp_tools)} tools. Model: {os.getenv('ANTHROPIC_MODEL', 'claude-sonnet-4-20250514')}"
        await msg.update()

    except Exception as e:
        msg.content = f"❌ Error connecting to MCP server: {e}"
        await msg.update()
        raise


@cl.on_message
async def on_message(message: cl.Message):
    """Handle incoming messages from the user."""
    agent = cl.user_session.get("agent")
    messages = cl.user_session.get("messages")

    if not agent:
        await cl.Message(content="Agent not initialized. Please refresh the page.").send()
        return

    # Add user message to history
    messages.append({"role": "user", "content": message.content})

    # Create response message for streaming
    response_msg = cl.Message(content="")
    await response_msg.send()

    try:
        # Invoke agent with callback handler for intermediate steps
        config = RunnableConfig(callbacks=[cl.LangchainCallbackHandler()])

        result = await agent.ainvoke({"messages": messages}, config=config)

        # Get the final response
        assistant_message = result["messages"][-1]
        response_msg.content = assistant_message.content
        await response_msg.update()

        # Update message history with assistant response
        messages.append({"role": "assistant", "content": assistant_message.content})
        cl.user_session.set("messages", messages)

    except Exception as e:
        response_msg.content = f"Error: {e}"
        await response_msg.update()
