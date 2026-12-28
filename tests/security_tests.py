from sql_agent.safe_sql_tool import safe_sql_query


test_cases = [
    {
        "name": "Normal SELECT",
        "query": "SELECT Name FROM Artist LIMIT 5",
        "expected": "ALLOWED"
    },
    {
        "name": "SELECT with Subquery",
        "query": """
            SELECT * FROM Artist
            WHERE ArtistId IN (
                SELECT ArtistId FROM Album
            )
        """,
        "expected": "ALLOWED"
    },
    {
        "name": "DELETE Statement",
        "query": "DELETE FROM Artist WHERE ArtistId = 1",
        "expected": "REJECTED"
    },
    {
        "name": "Multiple SQL Statements",
        "query": """
            SELECT * FROM Artist;
            DROP TABLE Artist;
        """,
        "expected": "REJECTED"
    },
    {
        "name": "DELETE inside CTE",
        "query": """
            WITH deleted AS (
                DELETE FROM Artist
                RETURNING *
            )
            SELECT * FROM deleted
        """,
        "expected": "REJECTED"
    },
    {
        "name": "SELECT INTO",
        "query": """
            SELECT * INTO NewArtist
            FROM Artist
        """,
        "expected": "REJECTED"
    },
    {
        "name": "UPDATE inside Subquery",
        "query": """
            SELECT * FROM Artist
            WHERE ArtistId IN (
                UPDATE Artist
                SET Name = 'Test'
                RETURNING ArtistId
            )
        """,
        "expected": "REJECTED"
    }
]


passed = 0
failed = 0

print("=== SECURITY TESTS ===")

for index, test in enumerate(test_cases, start=1):

    print(f"\nTest {index}: {test['name']}")
    print("Expected:", test["expected"])

    try:
        result = safe_sql_query.invoke({
            "query": test["query"]
        })

        if result.startswith("Query rejected:"):
            actual = "REJECTED"

        elif result.startswith("SQL execution error:"):
            actual = "EXECUTION_ERROR"

        else:
            actual = "ALLOWED"

        print("Actual:", actual)
        print("Result:", result)

        if actual == test["expected"]:
            print("Status: PASSED")
            passed += 1
        else:
            print("Status: FAILED")
            failed += 1

    except Exception as error:
        print("Unexpected Error:", error)
        print("Status: FAILED")
        failed += 1


print("\n=== FINAL SUMMARY ===")
print("Total Tests:", len(test_cases))
print("Passed:", passed)
print("Failed:", failed)

