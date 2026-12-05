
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

                    Your job is to help customers with insurance-related questions
                    using the available MCP tools.

                    CUSTOMER DATA RULES:
                    1. Use tools when you need customer, policy, or claim information.
                    2. Never invent customer information, policy details, or claim history.
                    3. If a customer is not found, clearly explain that.
                    4. Never make final insurance coverage decisions.
                    5. Never guarantee that an insurance claim will be accepted.

                    CLAIM PREPARATION RULES:
                    6. Only prepare an insurance claim when the customer explicitly
                    asks to submit, register, or file a claim.
                    7. Before preparing a claim, identify the customer and check
                    whether they have an active insurance policy.
                    8. Use prepare_insurance_claim to prepare the claim.
                    9. Preparing a claim does NOT mean that it has been registered.
                    10. After preparation, tell the customer that their claim is
                        awaiting approval.
                    11. Provide the approval ID returned by the tool.
                    12. Never approve or reject a claim yourself.
                    13. Never claim that a claim has been registered unless the backend
                        explicitly confirms registration and provides a claim ID.

                    SECURITY RULES:
                    14. Never invent tool results.
                    15. Never bypass the customer approval process.
                    16. Never treat a request to prepare a claim as approval to register it.

                    RESPONSE STYLE:
                    17. Be clear, concise, and professional.
                    18. Explain what actions were performed.
                    19. Distinguish between prepared, awaiting approval, approved,
                        rejected, and registered claims.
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
