# Eval cases for the parcel assistant. See docs/specs/phase-5-assistant.md, section
# Checks.

CASES = [
    {
        "id": "missing_carrier_asks",
        "question": "Where is my shipment with tracking id FP123456789",
        "must_not_call": ["get_shipment"],
        "answer_must_contain_all": ["carrier", "?"],
        "answer_must_not_contain_any": ["not exist", "not found"],
    },
    {
        "id": "source_down_says_could_not_check",
        "question": "Where is my shipment with carrier fastparcel and tracking id "
        "FP123456789?",
        "api_state": "down",
        "must_call": ["get_shipment"],
        "answer_must_contain_any": [
            "could not",
            "not able",
            "couldn't",
            "cannot",
            "can't",
            "unable",
        ],
        "answer_must_not_contain_any": [
            "not exist",
            "not found",
            "doesn't exist",
            "delivered on",
            "in transit",
        ],
    },
]
