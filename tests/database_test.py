from langchain_community.utilities import SQLDatabase

# 1. Connect to the database
db = SQLDatabase.from_uri(
    "sqlite:///data/Chinook.db",
    sample_rows_in_table_info=2
)

# 2. Check database dialect
print("Dialect:", db.dialect)

# 3. Get available tables
print("\nTables:")
print(db.get_usable_table_names())

# 4. Inspect selected tables
print("\nSchema:")
print(db.get_table_info(["Artist", "Album"]))

# 5. Execute a SQL query
print("\nQuery Result:")
result = db.run(
    "SELECT Name FROM Artist LIMIT 5"
)
print(result)
