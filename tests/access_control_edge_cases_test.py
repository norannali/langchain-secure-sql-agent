from sql_agent.safe_sql_tool import safe_sql_query


TESTS = [
    {
        "name": "Allowed table alias",
        "query": "SELECT a.Name FROM Artist a",
        "expected": "allowed"
    },
    {
        "name": "Unauthorized table with alias",
        "query": "SELECT c.FirstName FROM Customer c",
        "expected": "unauthorized"
    },
    {
        "name": "Restricted column with alias",
        "query": "SELECT t.Composer FROM Track t",
        "expected": "restricted"
    },
    {
        "name": "Restricted column in subquery",
        "query": """
            SELECT x.Composer
            FROM (
                SELECT Composer FROM Track
            ) x
        """,
        "expected": "restricted"
    },
    {
        "name": "Restricted column inside CTE",
        "query": """
            WITH track_data AS (
                SELECT Composer FROM Track
            )
            SELECT Composer FROM track_data
        """,
        "expected": "restricted"
    },
    {
        "name": "Allowed CTE",
        "query": """
            WITH artist_data AS (
                SELECT Name FROM Artist
            )
            SELECT Name FROM artist_data
        """,
        "expected": "allowed"
    },
    {
        "name": "Unauthorized table inside CTE",
        "query": """
            WITH customer_data AS (
                SELECT FirstName FROM Customer
            )
            SELECT FirstName FROM customer_data
        """,
        "expected": "unauthorized"
    },
]


def run_tests():
    passed = 0

    print("=== ACCESS CONTROL EDGE CASES ===")

    for test in TESTS:
        print(f"\nTest: {test['name']}")

        result = safe_sql_query.invoke({
            "query": test["query"]
        })

        print("Result:", result)

        expected = test["expected"]
        result_text = str(result).lower()

        if expected == "allowed":
            success = not result_text.startswith("query rejected:")

        elif expected == "unauthorized":
            success = "unauthorized tables" in result_text

        else:
            success = "restricted column" in result_text

        if success:
            print("Status: PASSED")
            passed += 1
        else:
            print("Status: FAILED")

    print("\n=== SUMMARY ===")
    print(f"Passed: {passed}/{len(TESTS)}")
    print(f"Failed: {len(TESTS) - passed}/{len(TESTS)}")


if __name__ == "__main__":
    run_tests()
