from langchain.tools import tool
from sqlalchemy import inspect

from sql_agent.safe_sql_tool import db
from sql_agent.schema_access import ALLOWED_TABLES
from sql_agent.column_access import RESTRICTED_COLUMNS


# ==========================================
# ALLOWED TABLE CONFIGURATION
# ==========================================

def get_allowed_table_mapping():

    available_tables = db.get_usable_table_names()

    normalized_allowed = {
        table.casefold()
        for table in ALLOWED_TABLES
    }

    return {
        table.casefold(): table
        for table in available_tables
        if table.casefold() in normalized_allowed
    }


def is_column_allowed(table_name: str, column_name: str) -> bool:

    restricted = RESTRICTED_COLUMNS.get(
        table_name.casefold(), set()
    )

    normalized_restricted = {
        column.casefold()
        for column in restricted
    }

    return column_name.casefold() not in normalized_restricted


# ==========================================
# RESTRICTED TABLE DISCOVERY
# ==========================================

@tool
def list_allowed_tables() -> str:
    """
    List only database tables authorized for this agent.
    """

    allowed_mapping = get_allowed_table_mapping()

    allowed_tables = sorted(allowed_mapping.values())

    return (
        "Authorized database tables:\n"
        + "\n".join(allowed_tables)
    )


# ==========================================
# FILTERED SCHEMA DISCOVERY
# ==========================================

def build_filtered_table_schema(
    inspector,
    table_name: str,
    allowed_mapping: dict
) -> str:

    output = [f"TABLE: {table_name}", "COLUMNS:"]

    columns = inspector.get_columns(table_name)

    allowed_columns = set()

    # --------------------------------------
    # Filter columns
    # --------------------------------------

    for column in columns:

        column_name = column["name"]

        if not is_column_allowed(table_name, column_name):
            continue

        allowed_columns.add(column_name.casefold())

        column_type = column["type"]
        nullable = column.get("nullable", True)

        output.append(
            f"- {column_name} ({column_type}), "
            f"Nullable: {nullable}"
        )

    # --------------------------------------
    # Primary Key
    # --------------------------------------

    primary_key = inspector.get_pk_constraint(table_name)

    primary_key_columns = primary_key.get(
        "constrained_columns", []
    ) or []

    visible_primary_keys = [
        column
        for column in primary_key_columns
        if column.casefold() in allowed_columns
    ]

    if visible_primary_keys:

        output.append(
            "PRIMARY KEY: "
            + ", ".join(visible_primary_keys)
        )

    # --------------------------------------
    # Foreign Keys
    # --------------------------------------

    foreign_keys = inspector.get_foreign_keys(table_name)

    visible_foreign_keys = []

    for foreign_key in foreign_keys:

        referred_table = foreign_key.get("referred_table")

        local_columns = foreign_key.get(
            "constrained_columns", []
        ) or []

        referred_columns = foreign_key.get(
            "referred_columns", []
        ) or []

        if not referred_table:
            continue

        # Only expose relationships to authorized tables.
        if referred_table.casefold() not in allowed_mapping:
            continue

        # Do not expose restricted columns through relationships.
        local_allowed = all(
            is_column_allowed(table_name, column)
            for column in local_columns
        )

        referred_allowed = all(
            is_column_allowed(referred_table, column)
            for column in referred_columns
        )

        if not local_allowed or not referred_allowed:
            continue

        visible_foreign_keys.append(
            f"{', '.join(local_columns)} -> "
            f"{referred_table}."
            f"{', '.join(referred_columns)}"
        )

    if visible_foreign_keys:

        output.append("FOREIGN KEYS:")

        for relationship in visible_foreign_keys:
            output.append(f"- {relationship}")

    return "\n".join(output)


# ==========================================
# RESTRICTED SCHEMA TOOL
# ==========================================

@tool
def get_allowed_schema(table_names: list[str]) -> str:
    """
    Retrieve filtered schema information for authorized tables.
    Restricted columns are never exposed.
    """

    if not table_names:
        return "Schema request rejected: No tables provided."

    allowed_mapping = get_allowed_table_mapping()

    requested_names = [
        name.strip()
        for name in table_names
        if isinstance(name, str) and name.strip()
    ]

    if not requested_names:
        return "Schema request rejected: Invalid table names."

    # --------------------------------------
    # Validate all requested tables
    # --------------------------------------

    unauthorized_tables = [
        name
        for name in requested_names
        if name.casefold() not in allowed_mapping
    ]

    if unauthorized_tables:

        blocked = ", ".join(sorted(set(unauthorized_tables)))

        return (
            "Schema access denied. "
            f"Unauthorized tables: {blocked}"
        )

    # --------------------------------------
    # Remove duplicate table requests
    # --------------------------------------

    resolved_names = list(dict.fromkeys(
        allowed_mapping[name.casefold()]
        for name in requested_names
    ))

    try:

        inspector = inspect(db._engine)

        schema_results = []

        for table_name in resolved_names:

            table_schema = build_filtered_table_schema(
                inspector,
                table_name,
                allowed_mapping
            )

            schema_results.append(table_schema)

        return "\n\n".join(schema_results)

    except Exception as error:

        return f"Schema retrieval error: {error}"
