from sql_agent.schema_access import validate_table_access


test_cases = [

    {
        "name": "Allowed Table",
        "query": "SELECT * FROM Artist",
        "expected": True
    },

    {
        "name": "Restricted Table",
        "query": "SELECT * FROM Customer",
        "expected": False
    },

    {
        "name": "Allowed JOIN",
        "query": """
            SELECT ar.Name, al.Title
            FROM Artist ar
            JOIN Album al
                ON ar.ArtistId = al.ArtistId
        """,
        "expected": True
    },

    {
        "name": "JOIN with Restricted Table",
        "query": """
            SELECT ar.Name, c.FirstName
            FROM Artist ar
            JOIN Customer c
                ON ar.ArtistId = c.CustomerId
        """,
        "expected": False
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
        "expected": False
    },

    {
        "name": "Allowed CTE",
        "query": """
            WITH artist_data AS (
                SELECT Name
                FROM Artist
            )
            SELECT *
            FROM artist_data
        """,
        "expected": True
    },

    {
        "name": "CTE with Restricted Table",
        "query": """
            WITH customer_data AS (
                SELECT FirstName
                FROM Customer
            )
            SELECT *
            FROM customer_data
        """,
        "expected": False
    },

    {
        "name": "Multiple Allowed Tables",
        "query": """
            SELECT t.Name, g.Name
            FROM Track t
            JOIN Genre g
                ON t.GenreId = g.GenreId
        """,
        "expected": True
    }
]


print("=== SCHEMA ACCESS SECURITY TESTS ===")

passed = 0

for index, test in enumerate(test_cases, start=1):

    is_allowed, message = validate_table_access(
        test["query"]
    )

    actual = is_allowed
    expected = test["expected"]

    status = "PASSED" if actual == expected else "FAILED"

    if status == "PASSED":
        passed += 1

    print(f"\nTest {index}: {test['name']}")
    print(f"Expected: {'ALLOWED' if expected else 'REJECTED'}")
    print(f"Actual: {'ALLOWED' if actual else 'REJECTED'}")
    print(f"Message: {message}")
    print(f"Status: {status}")


print("\n=== SUMMARY ===")
print(f"Passed: {passed}/{len(test_cases)}")
print(f"Failed: {len(test_cases) - passed}/{len(test_cases)}")
