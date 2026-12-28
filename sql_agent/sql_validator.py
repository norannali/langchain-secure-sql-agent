import sqlglot
from sqlglot import exp


BLOCKED_FUNCTIONS = {
    "load_extension",
    "readfile",
    "writefile",
}


def validate_sql(query: str) -> tuple[bool, str]:
    """
    Allow one read-only SELECT query, including set operations.
    Reject DML, DDL, commands, unsafe nested operations,
    and restricted SQLite functions.
    """

    try:
        statements = sqlglot.parse(query, read="sqlite")

        if not statements or any(stmt is None for stmt in statements):
            return False, "Empty SQL query."

        if len(statements) != 1:
            return False, "Multiple SQL statements are not allowed."

        statement = statements[0]

        allowed_root_types = (exp.Select, exp.SetOperation)

        if not isinstance(statement, allowed_root_types):
            return False, "Only SELECT queries are allowed."

        for node in statement.walk():

            # Reject write and schema-changing operations.
            if isinstance(node, (exp.DML, exp.DDL, exp.Command, exp.Into)):
                return False, f"Unsafe SQL operation detected: {node.key}"

            # Reject dangerous or restricted SQLite functions.
            if isinstance(node, exp.Anonymous):
                function_name = node.name.casefold()

                if function_name in BLOCKED_FUNCTIONS:
                    return False, (
                        f"Restricted SQL function detected: {function_name}"
                    )

                # SQLite PRAGMA table-valued functions expose metadata.
                if function_name.startswith("pragma_"):
                    return False, (
                        f"Restricted SQLite metadata function: {function_name}"
                    )

        return True, "Query is valid."

    except sqlglot.errors.ParseError as error:
        return False, f"SQL parsing error: {error}"
