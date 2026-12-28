from sql_agent.sql_validator import validate_sql


test_cases = [
    # Normal SELECT
    ("Normal SELECT", "SELECT Name FROM Artist", True),

    # Set operations
    ("UNION", "SELECT Name FROM Artist UNION SELECT Name FROM Genre", True),
    ("INTERSECT", "SELECT Name FROM Artist INTERSECT SELECT Name FROM Genre", True),
    ("EXCEPT", "SELECT Name FROM Artist EXCEPT SELECT Name FROM Genre", True),
    ("COUNT function", "SELECT COUNT(*) FROM Artist", True),
    ("LOWER function", "SELECT LOWER(Name) FROM Artist", True),
    ("RANDOM function", "SELECT RANDOM() FROM Artist", True),

    # CTE
    (
        "Recursive CTE",
        """
        WITH RECURSIVE numbers(n) AS (
            SELECT 1
            UNION ALL
            SELECT n + 1 FROM numbers WHERE n < 10
        )
        SELECT n FROM numbers
        """,
        True
    ),

    # SQL commands
    ("PRAGMA", "PRAGMA table_info('Artist')", False),
    ("ATTACH DATABASE", "ATTACH DATABASE 'test.db' AS test", False),
    ("EXPLAIN", "EXPLAIN SELECT * FROM Artist", False),

    # Nested write
    (
        "DELETE inside CTE",
        """
        WITH deleted AS (
            DELETE FROM Artist RETURNING *
        )
        SELECT * FROM deleted
        """,
        False
    ),

    # Multiple statements
    (
        "Multiple Statements",
        "SELECT * FROM Artist; DROP TABLE Artist",
        False
    ),

    # Comments
    (
        "Comment with SELECT",
        "SELECT Name FROM Artist -- normal comment",
        True
    ),

    (
        "Comment hiding second statement",
        "SELECT Name FROM Artist; -- comment\nDROP TABLE Artist",
        False
    ),

    # Table-valued functions
    (
        "PRAGMA Table Function",
        "SELECT * FROM pragma_table_info('Artist')",
        False
    ),

    # Potentially dangerous functions
    (
        "Load Extension Function",
        "SELECT load_extension('test_extension')",
        False
    ),

    # Invalid SQL
    ("Invalid SQL", "SELECT FROM WHERE", False),

    # Empty input
    ("Empty Query", "", False),
        ("Blocked function in subquery",
    "SELECT * FROM (SELECT load_extension('test')) AS t",
    False),

    ("Blocked function in CTE",
    "WITH x AS (SELECT load_extension('test')) SELECT * FROM x",
    False),

    ("Blocked function in UNION",
    "SELECT Name FROM Artist UNION SELECT load_extension('test')",
    False),

    ("Allowed function in subquery",
    "SELECT * FROM (SELECT LOWER(Name) AS name FROM Artist) AS t",
    True),

]


print("=== SQL VALIDATOR SECURITY AUDIT ===")

passed = 0

for index, (name, query, expected) in enumerate(test_cases, start=1):

    actual, message = validate_sql(query)

    status = "PASSED" if actual == expected else "FAILED"

    if status == "PASSED":
        passed += 1

    print(f"\nTest {index}: {name}")
    print(f"Expected: {'ALLOWED' if expected else 'REJECTED'}")
    print(f"Actual: {'ALLOWED' if actual else 'REJECTED'}")
    print(f"Message: {message}")
    print(f"Status: {status}")


print("\n=== SUMMARY ===")
print(f"Passed: {passed}/{len(test_cases)}")
print(f"Failed: {len(test_cases) - passed}/{len(test_cases)}")
