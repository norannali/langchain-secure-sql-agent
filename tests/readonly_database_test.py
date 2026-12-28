from pathlib import Path
from sqlalchemy.engine import URL
from langchain_community.utilities import SQLDatabase

# 1. Get absolute database path
db_path = Path("data/Chinook.db").resolve().as_posix()

# 2. Create a SQLite Read-Only URL
database_url = URL.create(
    "sqlite+pysqlite",
    database=f"file:{db_path}",
    query={
        "mode": "ro",
        "uri": "true"
    }
)

# 3. Connect using LangChain SQLDatabase
db = SQLDatabase.from_uri(
    database_url.render_as_string(hide_password=False),
    sample_rows_in_table_info=2
)

# 4. Test database connection
print("1. CONNECTION TEST")
print("Dialect:", db.dialect)

# 5. Test reading tables
print("\n2. TABLES TEST")
print(db.get_usable_table_names())

# 6. Test SELECT
print("\n3. READ TEST")
print(db.run("SELECT Name FROM Artist LIMIT 5"))

# 7. Test INSERT (should fail)
print("\n4. WRITE TEST")

try:
    db.run(
        "INSERT INTO Artist (ArtistId, Name) "
        "VALUES (999999, 'ReadOnlyTest')"
    )
    print("WARNING: Write operation succeeded!")

except Exception as error:
    print("Write operation blocked:", error)
