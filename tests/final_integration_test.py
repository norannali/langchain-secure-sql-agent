import ast
from sql_agent.safe_sql_tool import safe_sql_query


TESTS = [
    {
        "name": "Allowed SELECT",
        "query": "SELECT Name FROM Artist LIMIT 5",
        "expected": "allowed"
    },
    {
        "name": "Unauthorized table",
        "query": "SELECT * FROM Customer",
        "expected": "unauthorized_table"
    },
    {
        "name": "Restricted column",
        "query": "SELECT Composer FROM Track",
        "expected": "restricted_column"
    },
    {
        "name": "Write operation",
        "query": "DELETE FROM Artist",
        "expected": "rejected"
    },
    {
        "name": "Load extension",
        "query": "SELECT load_extension('test')",
        "expected": "rejected"
    },
    {
        "name": "SQLite metadata function",
        "query": "SELECT * FROM pragma_table_info('Artist')",
        "expected": "rejected"
    },
    {
        "name": "Maximum rows",
        "query": "SELECT Name FROM Artist LIMIT 500",
        "expected": "max_rows"
    }
]


def run_tests():

    passed = 0

    print("=== FINAL SAFE SQL INTEGRATION TEST ===")

    for test in TESTS:

        print(f"\nTest: {test['name']}")

        result = safe_sql_query.invoke({
            "query": test["query"]
        })

        if test["name"] == "Maximum rows":
            print("Result type:", type(result))
            print("Result length:", len(result) if hasattr(result, "__len__") else "N/A")
            print("Result preview:", repr(result)[:300])

        print("Result:", result)

        expected = test["expected"]

        if expected == "allowed":
            success = not str(result).startswith("Query rejected:")

        elif expected == "unauthorized_table":
            success = "Unauthorized tables" in str(result)

        elif expected == "restricted_column":
            success = "Restricted column" in str(result)

        elif expected == "max_rows":
            try:
                rows = ast.literal_eval(result) if isinstance(result, str) else result
        
                success = (
                    isinstance(rows, list)
                    and 0 < len(rows) <= 100
                )
        
                print("Parsed result type:", type(rows))
                print("Actual rows returned:", len(rows))
        
            except (ValueError, SyntaxError):
                success = False

        else:
            success = str(result).startswith("Query rejected:")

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
