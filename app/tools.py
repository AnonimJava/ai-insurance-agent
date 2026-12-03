POLICIES = {
    "home": {
        "name": "Home Insurance",
        "covers": [
            "water damage",
            "fire",
            "storm",
            "theft"
        ]
    },
    "car": {
        "name": "Car Insurance",
        "covers": [
            "collision",
            "theft",
            "glass damage"
        ]
    }
}


def get_policy_information(policy_type: str):
    return POLICIES.get(policy_type)


def get_required_documents(claim_type: str):
    documents = {
        "water_damage": [
            "photos of the damage",
            "description of the incident",
            "repair estimate"
        ],
        "car_accident": [
            "photos of the vehicle",
            "accident description",
            "police report if applicable"
        ]
    }

    return documents.get(claim_type, [])