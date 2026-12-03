
import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command="python",
        args=["-m", "app.mcp_server"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\n1. Finding customer...\n")

            customer = await session.call_tool(
                "find_customer",
                {
                    "email": "john@example.com"
                }
            )

            print(customer.content)

            print("\n2. Checking insurance policy...\n")

            policy = await session.call_tool(
                "check_insurance_policy",
                {
                    "email": "john@example.com"
                }
            )

            print(policy.content)

            print("\n3. Checking claim history...\n")

            history = await session.call_tool(
                "check_claim_history",
                {
                    "email": "john@example.com"
                }
            )

            print(history.content)


if __name__ == "__main__":
    asyncio.run(main())
