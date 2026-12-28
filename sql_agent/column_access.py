from sqlglot import parse_one, exp


# ==========================================
# COLUMN ACCESS POLICY
# ==========================================

RESTRICTED_COLUMNS = {
    "track": {
        "composer",
        "unitprice",
    }
}


def validate_column_access(
    query: str,
) -> tuple[bool, str]:

    try:
        statement = parse_one(query, read="sqlite")

        # Identify CTE names.
        cte_names = {
            cte.alias_or_name.casefold()
            for cte in statement.find_all(exp.CTE)
        }

        # Map table aliases to physical table names.
        alias_to_table = {}
        referenced_tables = set()

        for table in statement.find_all(exp.Table):

            table_name = table.name.casefold()

            if table_name in cte_names:
                continue

            referenced_tables.add(table_name)

            alias_to_table[table.alias_or_name.casefold()] = table_name
            alias_to_table[table_name] = table_name

        # Detect wildcard expressions (SELECT * and table.*).
        for star in statement.find_all(exp.Star):

            parent = star.parent

            # COUNT(*) does not expose restricted column values.
            if isinstance(parent, exp.Func):
                continue

            select_scope = star.find_ancestor(exp.Select)

            if select_scope is None:
                continue

            # Handle table.* separately.
            if isinstance(parent, exp.Column) and parent.table:

                qualifier = parent.table.casefold()
                table_name = alias_to_table.get(qualifier)

                if table_name and RESTRICTED_COLUMNS.get(table_name):
                    return (
                        False,
                        f"Access denied. SELECT * is not allowed "
                        f"for table: {table_name}"
                    )

            # Handle SELECT *.
            else:

                scope_tables = {
                    table.name.casefold()
                    for table in select_scope.find_all(exp.Table)
                    if table.name
                    and table.name.casefold() not in cte_names
                }

                for table_name in scope_tables:

                    if RESTRICTED_COLUMNS.get(table_name):
                        return (
                            False,
                            f"Access denied. SELECT * is not allowed "
                            f"for table: {table_name}"
                        )

        # Check every column reference.
        for column in statement.find_all(exp.Column):

            column_name = column.name.casefold()
            qualifier = column.table.casefold() if column.table else None

            # Handle SELECT * and alias.*.
            if column.is_star:

                if qualifier:
                    table_name = alias_to_table.get(qualifier)

                    if table_name and RESTRICTED_COLUMNS.get(table_name):
                        return (
                            False,
                            f"Access denied. SELECT * is not allowed "
                            f"for table: {table_name}"
                        )

                else:
                    for table_name in referenced_tables:
                        if RESTRICTED_COLUMNS.get(table_name):
                            return (
                                False,
                                f"Access denied. SELECT * is not allowed "
                                f"for table: {table_name}"
                            )

                continue

            # Qualified column: t.Composer
            if qualifier:

                table_name = alias_to_table.get(qualifier)

                # CTE aliases and derived-table aliases are not
                # physical table aliases. Their underlying queries
                # are inspected separately.
                if table_name is None:
                    continue

                restricted = RESTRICTED_COLUMNS.get(
                    table_name, set()
                )

                if column_name in restricted:
                    return (
                        False,
                        f"Access denied. Restricted column: "
                        f"{table_name}.{column_name}"
                    )

            # Unqualified column: Composer
            else:

                for table_name in referenced_tables:

                    restricted = RESTRICTED_COLUMNS.get(
                        table_name, set()
                    )

                    if column_name in restricted:
                        return (
                            False,
                            f"Access denied. Restricted column: "
                            f"{table_name}.{column_name}"
                        )

        return True, "Column access is allowed."

    except Exception as error:

        return (
            False,
            f"Column access validation error: {error}"
        )
