
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)

    policies = relationship("Policy", back_populates="customer")
    claims = relationship("Claim", back_populates="customer")


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    policy_number = Column(String, unique=True, nullable=False)
    policy_type = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

    customer_id = Column(Integer, ForeignKey("customers.id"))

    customer = relationship("Customer", back_populates="policies")


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_type = Column(String, nullable=False)
    incident = Column(Text, nullable=False)
    status = Column(String, default="pending")
    confidence = Column(Float, default=0.0)

    customer_id = Column(Integer, ForeignKey("customers.id"))

    customer = relationship("Customer", back_populates="claims")


class PendingClaim(Base):
    __tablename__ = "pending_claims"

    approval_id = Column(String, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    claim_type = Column(String, nullable=False)
    incident = Column(Text, nullable=False)
    confidence = Column(Float, default=0.0)

    status = Column(
        String,
        default="awaiting_approval",
        nullable=False
    )

    claim_id = Column(
        Integer,
        ForeignKey("claims.id"),
        nullable=True
    )
