from sql_agent.restricted_schema_tools import (
    list_allowed_tables,
    get_allowed_schema
)


print("=== FILTERED SCHEMA DISCOVERY TESTS ===")


# Test 1: List allowed tables
print("\nTest 1: Allowed Tables")
print(list_allowed_tables.invoke({}))


# Test 2: Artist schema
print("\nTest 2: Artist Schema")
artist_schema = get_allowed_schema.invoke({
    "table_names": ["Artist"]
})
print(artist_schema)


# Test 3: Track schema
print("\nTest 3: Track Schema")
track_schema = get_allowed_schema.invoke({
    "table_names": ["Track"]
})
print(track_schema)

assert "Composer" not in track_schema
assert "UnitPrice" not in track_schema
assert "TrackId" in track_schema
assert "Name" in track_schema


# Test 4: Restricted table
print("\nTest 4: Restricted Table")
print(get_allowed_schema.invoke({
    "table_names": ["Customer"]
}))


# Test 5: Mixed allowed and restricted tables
print("\nTest 5: Mixed Tables")
print(get_allowed_schema.invoke({
    "table_names": ["Artist", "Customer"]
}))


# Test 6: Multiple allowed tables
print("\nTest 6: Multiple Allowed Tables")
print(get_allowed_schema.invoke({
    "table_names": ["Artist", "Album", "Track"]
}))


# Test 7: Empty request
print("\nTest 7: Empty Request")
print(get_allowed_schema.invoke({
    "table_names": []
}))


print("\n=== SUMMARY ===")
print("Restricted columns are hidden from schema discovery.")
