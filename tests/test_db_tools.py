from app.db_tools import get_customer
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app import db_models


@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()




@pytest.fixture
def test_customer(test_db):
    customer = db_models.Customer(
        full_name="Test John",
        email="test@example.com"
    )

    test_db.add(customer)
    test_db.commit()
    test_db.refresh(customer)

    policy = db_models.Policy(
        policy_number="TEST-001",
        policy_type="Home",
        is_active=True,
        customer_id=customer.id
    )

    test_db.add(policy)
    test_db.commit()

    return customer



def test_customer_exists(test_customer):
    assert test_customer.full_name == "Test John"
    assert test_customer.email == "test@example.com"


def test_get_customer(test_db, test_customer):
    result = get_customer(
        "test@example.com",
        db=test_db
    )

    assert result["full_name"] == "Test John"
    assert result["email"] == "test@example.com"
    assert result["id"] == test_customer.id