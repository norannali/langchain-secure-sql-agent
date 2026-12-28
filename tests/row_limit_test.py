from sql_agent.safe_sql_tool import enforce_row_limit

test_queries = [
    "SELECT * FROM Artist",
    "SELECT * FROM Artist LIMIT 5",
    "SELECT * FROM Artist LIMIT 500",
]

for query in test_queries:

    print("\nOriginal Query:")
    print(query)

    safe_query = enforce_row_limit(query)

    print("Safe Query:")
    print(safe_query)
