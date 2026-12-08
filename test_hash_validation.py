# Step 9.30 - Missing required fields in entries

required_fields = ["commit_hash", "category", "description"]

ai_response = {
    "entries": [
        {
            "commit_hash": "abc123",
            "category": "Feature"
        }
    ]
}

for entry in ai_response["entries"]:
    missing_fields = [
        field for field in required_fields
        if field not in entry
    ]

    if missing_fields:
        print("TEST PASSED: Missing required fields detected:", missing_fields)
    else:
        print("TEST FAILED: Missing required fields were accepted.")
