import sqlite3
import time

QUERY_TIMEOUT_SECONDS = 2
CHECK_INTERVAL = 1000

connection = sqlite3.connect(":memory:")

start_time = time.monotonic()


def timeout_handler():
    elapsed_time = time.monotonic() - start_time

    if elapsed_time >= QUERY_TIMEOUT_SECONDS:
        return 1  # Interrupt query

    return 0  # Continue query


connection.set_progress_handler(
    timeout_handler,
    CHECK_INTERVAL
)

try:
    print("Executing query...")

    connection.execute("""
        WITH RECURSIVE numbers(n) AS (
            SELECT 1
            UNION ALL
            SELECT n + 1
            FROM numbers
            WHERE n < 1000000000
        )
        SELECT SUM(n) FROM numbers
    """).fetchone()

    print("Query completed successfully.")

except sqlite3.OperationalError as error:
    if "interrupted" in str(error).lower():
        print("Query Timeout: Execution was interrupted.")
    else:
        print("SQL Error:", error)

finally:
    connection.close()
