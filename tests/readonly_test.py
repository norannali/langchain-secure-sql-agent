import sqlite3
from pathlib import Path

# Get the absolute database path
db_path = Path("data/Chinook.db").resolve().as_posix()

# Open database in read-only mode
connection = sqlite3.connect(
    f"file:{db_path}?mode=ro",
    uri=True
)

try:
    # Test 1: Read data
    print("1. READ TEST")

    result = connection.execute(
        "SELECT Name FROM Artist LIMIT 5"
    ).fetchall()

    print(result)

    # Test 2: Attempt to modify data
    print("\n2. WRITE TEST")

    connection.execute(
        "INSERT INTO Artist (ArtistId, Name) VALUES (999999, 'ReadOnlyTest')"
    )

    print("WARNING: Write operation succeeded!")

except sqlite3.OperationalError as error:
    print("Write operation blocked:", error)

finally:
    connection.close()
