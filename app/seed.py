
from app.database import SessionLocal, engine, Base
from app.db_models import Customer, Policy

Base.metadata.create_all(bind=engine)


def seed_database():
    db = SessionLocal()

    try:
        # Проверяем, есть ли уже клиенты
        if db.query(Customer).first():
            print("Database already contains data.")
            return

        customer1 = Customer(
            full_name="John Smith",
            email="john@example.com"
        )

        customer2 = Customer(
            full_name="Emily Johnson",
            email="emily@example.com"
        )

        db.add_all([customer1, customer2])
        db.flush()

        policy1 = Policy(
            policy_number="HOME-2026-001",
            policy_type="home",
            is_active=True,
            customer_id=customer1.id
        )

        policy2 = Policy(
            policy_number="CAR-2026-002",
            policy_type="car",
            is_active=True,
            customer_id=customer2.id
        )

        db.add_all([policy1, policy2])
        db.commit()

        print("Test data created successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
