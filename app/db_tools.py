from sqlalchemy import update
from app.database import SessionLocal
from app.db_models import Customer, Policy, Claim, PendingClaim
import uuid


def get_customer(email: str, db=None):
    close_db = db is None

    if close_db:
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
        if close_db:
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



def prepare_claim(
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

        active_policy = db.query(Policy).filter(
            Policy.customer_id == customer.id,
            Policy.is_active == True
        ).first()

        if not active_policy:
            return {"error": "No active insurance policy found"}

        approval_id = str(uuid.uuid4())

        pending_claim = PendingClaim(
            approval_id=approval_id,
            customer_id=customer.id,
            claim_type=claim_type,
            incident=incident,
            confidence=confidence,
            status="awaiting_approval"
        )

        db.add(pending_claim)
        db.commit()

        return {
            "message": "Claim is awaiting customer approval",
            "approval_id": approval_id,
            "status": "awaiting_approval",
            "customer": customer.full_name,
            "claim_type": claim_type
        }

    finally:
        db.close()


def approve_claim(approval_id: str, confirmed: bool):
    db = SessionLocal()

    try:
        new_status = "approved" if confirmed else "rejected"

        result = db.execute(
            update(PendingClaim)
            .where(
                PendingClaim.approval_id == approval_id,
                PendingClaim.status == "awaiting_approval"
            )
            .values(status=new_status)
        )

        # No rows updated means the request is invalid,
        # already processed, or the approval ID does not exist.
        if result.rowcount == 0:
            db.rollback()

            pending = db.query(PendingClaim).filter(
                PendingClaim.approval_id == approval_id
            ).first()

            if not pending:
                return {"error": "Pending claim not found"}

            return {"error": "Claim is not awaiting approval"}

        if not confirmed:
            db.commit()

            return {
                "message": "Claim registration cancelled",
                "status": "rejected"
            }

        pending = db.query(PendingClaim).filter(
            PendingClaim.approval_id == approval_id
        ).first()

        claim = Claim(
            customer_id=pending.customer_id,
            claim_type=pending.claim_type,
            incident=pending.incident,
            confidence=pending.confidence,
            status="pending"
        )

        db.add(claim)
        db.flush()

        pending.claim_id = claim.id

        db.commit()
        db.refresh(claim)

        return {
            "message": "Claim registered successfully",
            "claim_id": claim.id,
            "approval_id": approval_id,
            "status": claim.status
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()