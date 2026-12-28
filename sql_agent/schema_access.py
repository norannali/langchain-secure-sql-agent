import sqlglot
from sqlglot import exp


# ==========================================
# SCHEMA ACCESS CONFIGURATION
# ==========================================

ALLOWED_TABLES = {
    "artist",
    "album",
    "track",
    "genre",
    "mediatype",
}


# ==========================================
# TABLE ACCESS VALIDATION
# ==========================================

def validate_table_access(
    query: str,
    allowed_tables: set[str] = ALLOWED_TABLES
) -> tuple[bool, str]:

    try:
        statement = sqlglot.parse_one(
            query,
            read="sqlite"
        )

        # Collect CTE names so they are not treated
        # as physical database tables.

        cte_names = {
            cte.alias_or_name.casefold()
            for cte in statement.find_all(exp.CTE)
        }

        # Extract all referenced tables.

        referenced_tables = {
            table.name.casefold()
            for table in statement.find_all(exp.Table)
            if table.name
            and table.name.casefold() not in cte_names
        }

        # Normalize allowed table names.

        normalized_allowed = {
            name.casefold()
            for name in allowed_tables
        }

        # Identify unauthorized tables.

        unauthorized_tables = (
            referenced_tables - normalized_allowed
        )

        if unauthorized_tables:

            blocked = ", ".join(
                sorted(unauthorized_tables)
            )

            return (
                False,
                f"Access denied. Unauthorized tables: {blocked}"
            )

        return True, "Table access is allowed."

    except Exception as error:

        return (
            False,
            f"Table access validation error: {error}"
        )
