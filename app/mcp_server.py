
from mcp.server.fastmcp import FastMCP

from app.db_tools import (
    get_customer,
    get_policy,
    get_claim_history,
    prepare_claim
)

mcp = FastMCP("Insurance Agent")


@mcp.tool()
def find_customer(email: str) -> dict:
    """Find a customer by their email address."""
    return get_customer(email)


@mcp.tool()
def check_insurance_policy(email: str) -> list:
    """Get all insurance policies belonging to a customer."""
    return get_policy(email)


@mcp.tool()
def check_claim_history(email: str) -> list:
    """Get the claim history of a customer."""
    return get_claim_history(email)


@mcp.tool()
def prepare_insurance_claim(
    email: str,
    claim_type: str,
    incident: str,
    confidence: float
) -> dict:
    """
    Prepare an insurance claim for customer approval.

    This tool does not register the actual claim.
    The customer must explicitly approve it through the backend.
    """
    return prepare_claim(
        email=email,
        claim_type=claim_type,
        incident=incident,
        confidence=confidence
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
