
from fastapi import FastAPI
from pydantic import BaseModel

from app.agent import process_claim
from app.ollama_agent import process_with_mcp

from app.database import engine, Base
from app import db_models

from app.db_tools import (
    get_customer,
    get_policy,
    get_claim_history,
    create_claim as save_claim,
    approve_claim
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Insurance Claims Agent")


class ClaimRequest(BaseModel):
    message: str


class AgentChatRequest(BaseModel):
    message: str

class ClaimApprovalRequest(BaseModel):
    approval_id: str
    confirmed: bool

@app.get("/")
def root():
    return {
        "name": "AI Insurance Claims Agent",
        "status": "running"
    }


# Existing OpenAI endpoint
@app.post("/claims")
async def create_claim(request: ClaimRequest):
    result = await process_claim(request.message)
    return result


# Local Ollama + MCP agent
@app.post("/agent/chat")
async def agent_chat(request: AgentChatRequest):
    result = await process_with_mcp(request.message)

    return {
        "response": result,
        "model": "qwen3:8b"
    }

@app.post("/claims/approve")
def approve_claim_endpoint(request: ClaimApprovalRequest):
    result = approve_claim(
        approval_id=request.approval_id,
        confirmed=request.confirmed
    )

    return result

@app.get("/customers/{email}")
def customer_endpoint(email: str):
    return get_customer(email)


@app.get("/policies/{email}")
def policy_endpoint(email: str):
    return get_policy(email)


@app.get("/claims/history/{email}")
def claims_history_endpoint(email: str):
    return get_claim_history(email)


@app.post("/claims/test")
def test_create_claim(
    email: str,
    claim_type: str,
    incident: str,
    confidence: float = 0.9
):
    return save_claim(
        email,
        claim_type,
        incident,
        confidence
    )
