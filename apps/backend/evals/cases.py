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
]
