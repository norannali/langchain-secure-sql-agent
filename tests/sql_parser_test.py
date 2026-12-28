import sqlglot

queries = [
    "SELECT * FROM Artist",
    "INSERT INTO Artist VALUES (1, 'Test')",
    "UPDATE Artist SET Name = 'Test'",
    "DELETE FROM Artist",
    "DROP TABLE Artist"
]

for query in queries:
    parsed = sqlglot.parse_one(query, read="sqlite")

    print("\nQuery:", query)
    print("Parsed Type:", type(parsed).__name__)
    print("SQL Command:", parsed.key)
