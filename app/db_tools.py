
from app.database import SessionLocal
from app.db_models import Customer, Policy, Claim


def get_customer(email: str):
    db = SessionLocal()

    try:
        customer = db.query(Customer).filter(
            Customer.email == email
        ).first()

        if not customer:
            return {"error": "Customer not found"}

        return {
            "id": customer.id,
            "full_name": customer.full_name,
            "email": customer.email
        }

    finally:
        db.close()


def get_policy(email: str):
    db = SessionLocal()

    try:
        customer = db.query(Customer).filter(
            Customer.email == email
        ).first()

        if not customer:
            return {"error": "Customer not found"}

        policies = db.query(Policy).filter(
            Policy.customer_id == customer.id
        ).all()

        return [
            {
                "policy_number": policy.policy_number,
                "policy_type": policy.policy_type,
                "is_active": policy.is_active
            }
            for policy in policies
        ]

    finally:
        db.close()


def get_claim_history(email: str):
    db = SessionLocal()

    try:
        customer = db.query(Customer).filter(
            Customer.email == email
        ).first()

        if not customer:
            return {"error": "Customer not found"}

        claims = db.query(Claim).filter(
            Claim.customer_id == customer.id
        ).all()

        return [
            {
                "id": claim.id,
                "claim_type": claim.claim_type,
                "incident": claim.incident,
                "status": claim.status
            }
            for claim in claims
        ]

    finally:
        db.close()


def create_claim(
    email: str,
    claim_type: str,
    incident: str,
    confidence: float
):
    db = SessionLocal()

    try:
        customer = db.query(Customer).filter(
            Customer.email == email
        ).first()

        if not customer:
            return {"error": "Customer not found"}

        claim = Claim(
            customer_id=customer.id,
            claim_type=claim_type,
            incident=incident,
            confidence=confidence,
            status="pending"
        )

        db.add(claim)
        db.commit()
        db.refresh(claim)

        return {
            "message": "Claim created successfully",
            "claim_id": claim.id,
            "status": claim.status
        }

    finally:
        db.close()
