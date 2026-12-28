from sqlalchemy import create_engine, inspect

engine = create_engine("sqlite:///data/Chinook.db")

inspector = inspect(engine)

for table_name in inspector.get_table_names():
    print(f"\n{'=' * 40}")
    print(f"Table: {table_name}")

    print("\nColumns:")
    for column in inspector.get_columns(table_name):
        print(
            f"- {column['name']} "
            f"| Type: {column['type']} "
            f"| Nullable: {column['nullable']}"
        )

    print("\nPrimary Keys:")
    print(inspector.get_pk_constraint(table_name))

    print("\nForeign Keys:")
    print(inspector.get_foreign_keys(table_name))