import time
from pathlib import Path

import sqlglot
from sqlglot import exp

from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL
from sql_agent.column_access import validate_column_access
from langchain.tools import tool
from langchain_community.utilities import SQLDatabase

from sql_agent.sql_validator import validate_sql
from sql_agent.schema_access import validate_table_access


# ==========================================
# SECURITY CONFIGURATION
# ==========================================

MAX_ROWS = 100

QUERY_TIMEOUT_SECONDS = 2

CHECK_INTERVAL = 1000


# ==========================================
# DATABASE CONNECTION (READ ONLY)
# ==========================================

db_path = Path("data/Chinook.db").resolve().as_posix()

database_url = URL.create(
    "sqlite+pysqlite",
    database=f"file:{db_path}",
    query={
        "mode": "ro",
        "uri": "true"
    }
)

engine = create_engine(database_url)


# ==========================================
# SQLITE EXTENSION SECURITY
# ==========================================

@event.listens_for(engine, "connect")
def disable_extension_loading(dbapi_connection, connection_record):
    dbapi_connection.enable_load_extension(False)


db = SQLDatabase(
    engine=engine,
    sample_rows_in_table_info=2
)

# ==========================================
# QUERY TIMEOUT MANAGEMENT
# ==========================================

def get_raw_connection(connection):
    return connection.connection.driver_connection


def clear_timeout_handler(connection):
    try:
        raw_connection = get_raw_connection(connection)
        raw_connection.set_progress_handler(None, 0)
    except Exception:
        pass


@event.listens_for(engine, "before_cursor_execute")
def start_query_timeout(
    connection,
    cursor,
    statement,
    parameters,
    context,
    executemany
):

    start_time = time.monotonic()

    def timeout_handler():

        elapsed_time = time.monotonic() - start_time

        if elapsed_time >= QUERY_TIMEOUT_SECONDS:
            return 1

        return 0

    raw_connection = get_raw_connection(connection)

    raw_connection.set_progress_handler(
        timeout_handler,
        CHECK_INTERVAL
    )


@event.listens_for(engine, "after_cursor_execute")
def stop_query_timeout(
    connection,
    cursor,
    statement,
    parameters,
    context,
    executemany
):
    clear_timeout_handler(connection)


@event.listens_for(engine, "handle_error")
def handle_query_error(exception_context):

    connection = exception_context.connection

    if connection is not None:
        clear_timeout_handler(connection)


# ==========================================
# ROW LIMIT ENFORCEMENT
# ==========================================

def enforce_row_limit(
    query: str,
    max_rows: int = MAX_ROWS
) -> str:

    if max_rows <= 0:
        raise ValueError("max_rows must be positive.")

    statement = sqlglot.parse_one(
        query,
        read="sqlite"
    )

    limit_node = statement.args.get("limit")

    if limit_node is None:

        statement.set(
            "limit",
            exp.Limit(
                expression=exp.Literal.number(max_rows)
            )
        )

    else:

        limit_expression = limit_node.expression

        if (
            not isinstance(limit_expression, exp.Literal)
            or limit_expression.is_string
            or not str(limit_expression.this).isdigit()
            or int(limit_expression.this) <= 0
        ):
            raise ValueError(
                "LIMIT must be a positive integer."
            )

        current_limit = int(limit_expression.this)

        if current_limit > max_rows:

            limit_node.set(
                "expression",
                exp.Literal.number(max_rows)
            )

    return statement.sql(dialect="sqlite")


# ==========================================
# SAFE SQL EXECUTION TOOL
# ==========================================

@tool
def safe_sql_query(query: str) -> str:
    """
    Execute a validated SELECT query only against
    authorized tables, with read-only access,
    row limits, and query timeout protection.
    """

    # 1. SQL Validation

    is_valid, message = validate_sql(query)

    if not is_valid:
        return f"Query rejected: {message}"

    # 2. Schema Access Validation

    has_access, access_message = validate_table_access(query)

    if not has_access:
        return f"Query rejected: {access_message}"

    # 3. Column Access Validation

    has_column_access, column_message = validate_column_access(query)

    if not has_column_access:
        return f"Query rejected: {column_message}"

    # 4. Enforce Maximum Rows

    try:
        safe_query = enforce_row_limit(query)

    except Exception as error:
        return f"Query rejected: {error}"

    # 5. Execute Query with Timeout

    try:
        result = db.run(safe_query)
        return result

    except Exception as error:

        error_message = str(error).lower()

        if "interrupted" in error_message:

            return (
                "Query Timeout: "
                f"Execution exceeded {QUERY_TIMEOUT_SECONDS} seconds "
                "and was interrupted."
            )

        return f"SQL execution error: {error}"
