from sql_agent.safe_sql_tool import engine

print("=== SQLITE EXTENSION SECURITY TEST ===")

try:
    with engine.connect() as connection:
        connection.exec_driver_sql(
            "SELECT load_extension('test_extension')"
        )

    print("FAILED: Extension loading was not blocked.")

except Exception as error:
    message = str(error).lower()

    if "not authorized" in message or "authorization denied" in message:
        print("PASSED: SQLite blocked extension loading.")
    else:
        print("Unexpected error:", error)
