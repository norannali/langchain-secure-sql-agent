from sql_agent.safe_sql_tool import safe_sql_query


test_cases = [

    {
        "name": "Allowed Table",
        "query": "SELECT Name FROM Artist LIMIT 3",
        "expected": "ALLOWED"
    },

    {
        "name": "Restricted Table",
        "query": "SELECT FirstName FROM Customer LIMIT 3",
        "expected": "REJECTED"
    },

    {
        "name": "Allowed JOIN",
        "query": """
            SELECT ar.Name, al.Title
            FROM Artist ar
            JOIN Album al
                ON ar.ArtistId = al.ArtistId
            LIMIT 3
        """,
        "expected": "ALLOWED"
    },

    {
        "name": "Restricted JOIN",
        "query": """
            SELECT ar.Name, c.FirstName
            FROM Artist ar
            JOIN Customer c
                ON ar.ArtistId = c.CustomerId
            LIMIT 3
        """,
        "expected": "REJECTED"
    },

    {
        "name": "Restricted Subquery",
        "query": """
            SELECT *
            FROM Artist
            WHERE ArtistId IN (
                SELECT CustomerId
                FROM Customer
            )
        """,
        "expected": "REJECTED"
    },

    {
        "name": "Restricted CTE",
        "query": """
            WITH customer_data AS (
                SELECT FirstName
                FROM Customer
            )
            SELECT *
            FROM customer_data
        """,
        "expected": "REJECTED"
    }
]


print("=== SCHEMA INTEGRATION SECURITY TESTS ===")

passed = 0

for index, test in enumerate(test_cases, start=1):

    result = safe_sql_query.invoke({
        "query": test["query"]
    })

    actual = (
        "REJECTED"
        if result.startswith("Query rejected:")
        else "ALLOWED"
    )

    expected = test["expected"]

    status = "PASSED" if actual == expected else "FAILED"

    if status == "PASSED":
        passed += 1

    print(f"\nTest {index}: {test['name']}")
    print(f"Expected: {expected}")
    print(f"Actual: {actual}")
    print(f"Result: {result}")
    print(f"Status: {status}")


print("\n=== SUMMARY ===")
print(f"Passed: {passed}/{len(test_cases)}")
print(f"Failed: {len(test_cases) - passed}/{len(test_cases)}")
