
import json

from ollama import AsyncClient
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


MODEL = "qwen3:8b"

ollama_client = AsyncClient(host="http://localhost:11434")


async def process_with_mcp(user_message: str):

    server_params = StdioServerParameters(
        command="python",
        args=["-m", "app.mcp_server"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Discover MCP tools
            mcp_tools = await session.list_tools()

            # Convert MCP tools into Ollama tool format
            ollama_tools = []

            for tool in mcp_tools.tools:
                ollama_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema
                    }
                })

            messages = [
                {
                    "role": "system",
                    "content": """
You are an AI insurance assistant.

You have access to customer and insurance database tools.

Rules:
1. Use tools when you need customer or policy information.
2. Never invent customer or policy information.
3. Never make final insurance coverage decisions.
4. Never register a claim unless the customer explicitly asks
   you to submit or register one.
5. Explain the result clearly.
"""
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ]

            # Agent tool-calling loop
            for _ in range(5):

                response = await ollama_client.chat(
                    model=MODEL,
                    messages=messages,
                    tools=ollama_tools
                )

                if not response.message.tool_calls:
                    return response.message.content

                messages.append(response.message)

                for tool_call in response.message.tool_calls:

                    tool_name = tool_call.function.name
                    arguments = tool_call.function.arguments

                    print(f"Calling MCP tool: {tool_name}")
                    print(f"Arguments: {arguments}")

                    result = await session.call_tool(
                        tool_name,
                        arguments
                    )

                    tool_output = []

                    for item in result.content:
                        if hasattr(item, "text"):
                            tool_output.append(item.text)

                    output = "\n".join(tool_output)

                    messages.append({
                        "role": "tool",
                        "tool_name": tool_name,
                        "content": output
                    })

            return "Maximum number of tool calls reached."
