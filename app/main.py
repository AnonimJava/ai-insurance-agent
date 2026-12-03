from fastapi import FastAPI
from pydantic import BaseModel

from app.agent import process_claim

from app.database import engine, Base
from app import db_models

from app.db_tools import (
    get_customer,
    get_policy,
    get_claim_history,
    create_claim as save_claim
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Insurance Claims Agent")


class ClaimRequest(BaseModel):
    message: str


@app.post("/claims")
async def create_claim(request: ClaimRequest):
    result = await process_claim(request.message)
    return result


@app.get("/")
def root():
    return {
        "name": "AI Insurance Claims Agent",
        "status": "running"
    }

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