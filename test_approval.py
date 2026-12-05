
from app.db_tools import prepare_claim, approve_claim, get_claim_history

email = "john@example.com"

print("1. Preparing a new claim...")

prepared = prepare_claim(
    email=email,
    claim_type="fire_damage",
    incident="Smoke damage in the kitchen",
    confidence=0.88
)

print(prepared)

approval_id = prepared["approval_id"]

print("\n2. Rejecting claim...")

result = approve_claim(
    approval_id=approval_id,
    confirmed=False
)

print(result)

print("\n3. Checking claim history...")

history = get_claim_history(email)

print(history)
