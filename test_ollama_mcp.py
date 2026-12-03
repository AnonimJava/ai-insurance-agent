
import asyncio

from app.ollama_agent import process_with_mcp


async def main():

    message = """
    Please find the customer with email john@example.com.

    Check his insurance policies and tell me:
    - His full name
    - His policy number
    - His insurance type
    - Whether the policy is active

    Do not create a claim.
    """

    response = await process_with_mcp(message)

    print("\nAI AGENT RESPONSE:\n")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())
