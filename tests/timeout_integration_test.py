import time
from sql_agent.safe_sql_tool import safe_sql_query


def run_test(name, query):
    print(f"\n{name}")

    start = time.monotonic()

    result = safe_sql_query.invoke({
        "query": query
    })

    elapsed = time.monotonic() - start

    print("Elapsed:", round(elapsed, 3), "seconds")
    print("Result:", str(result)[:500])

    return result, elapsed


print("=== QUERY TIMEOUT INTEGRATION TEST ===")


# Test 1: Normal Query
run_test(
    "Test 1: Normal Query",
    "SELECT Name FROM Artist LIMIT 5"
)


# Test 2: Expensive Query
run_test(
    "Test 2: Expensive Query",
    """
    WITH RECURSIVE numbers(n) AS (
        SELECT 1
        UNION ALL
        SELECT n + 1
        FROM numbers
        WHERE n < 1000000000
    )
    SELECT SUM(n)
    FROM numbers
    """
)


# Test 3: Query After Timeout
run_test(
    "Test 3: Query After Timeout",
    "SELECT Name FROM Artist LIMIT 3"
)


print("\n=== TEST COMPLETED ===")
