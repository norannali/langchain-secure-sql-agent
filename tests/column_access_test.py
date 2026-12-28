from sql_agent.column_access import validate_column_access


test_cases = [
    {
        "name": "Allowed Column",
        "query": "SELECT Name FROM Track",
        "expected": True
    },
    {
        "name": "Restricted Column",
        "query": "SELECT Composer FROM Track",
        "expected": False
    },
    {
        "name": "Restricted Column with Alias",
        "query": "SELECT t.UnitPrice FROM Track t",
        "expected": False
    },
    {
        "name": "SELECT Star on Restricted Table",
        "query": "SELECT * FROM Track",
        "expected": False
    },
    {
        "name": "Allowed JOIN",
        "query": """
            SELECT t.Name, g.Name
            FROM Track t
            JOIN Genre g ON t.GenreId = g.GenreId
        """,
        "expected": True
    },
    {
        "name": "Restricted Column in WHERE",
        "query": """
            SELECT Name FROM Track
            WHERE UnitPrice > 1
        """,
        "expected": False
    },
    {
        "name": "Restricted Column in ORDER BY",
        "query": """
            SELECT Name FROM Track
            ORDER BY Composer
        """,
        "expected": False
    },
    {
        "name": "Restricted Column in Subquery",
        "query": """
            SELECT Name FROM Track
            WHERE TrackId IN (
                SELECT TrackId FROM Track
                WHERE Composer IS NOT NULL
            )
        """,
        "expected": False
    },
    {
        "name": "Allowed CTE",
        "query": """
            WITH tracks AS (
                SELECT Name, TrackId FROM Track
            )
            SELECT Name FROM tracks
        """,
        "expected": True
    },
    {
        "name": "Restricted Column in CTE",
        "query": """
            WITH tracks AS (
                SELECT Composer FROM Track
            )
            SELECT * FROM tracks
        """,
        "expected": False
    },
    {
        "name": "Table Wildcard",
        "query": "SELECT t.* FROM Track t",
        "expected": False
    },
    {
        "name": "COUNT Star",
        "query": "SELECT COUNT(*) FROM Track",
        "expected": True
    }
]


print("=== COLUMN ACCESS SECURITY TESTS ===")

passed = 0

for index, test in enumerate(test_cases, start=1):

    actual, message = validate_column_access(test["query"])

    status = "PASSED" if actual == test["expected"] else "FAILED"

    if status == "PASSED":
        passed += 1

    print(f"\nTest {index}: {test['name']}")
    print(f"Expected: {'ALLOWED' if test['expected'] else 'REJECTED'}")
    print(f"Actual: {'ALLOWED' if actual else 'REJECTED'}")
    print(f"Message: {message}")
    print(f"Status: {status}")


print("\n=== SUMMARY ===")
print(f"Passed: {passed}/{len(test_cases)}")
print(f"Failed: {len(test_cases) - passed}/{len(test_cases)}")
