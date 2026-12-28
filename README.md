# Secure SQL Agent with LangChain

A security-focused SQL Agent built with **LangChain, LangGraph, SQLAlchemy, SQLite, and SQLGlot**.

This project demonstrates how to build a Text-to-SQL agent that can answer natural-language questions using a database while applying multiple security controls before executing generated SQL queries.

The implementation uses the Chinook sample database and focuses on practical, reusable SQL security principles that can be adapted to different database systems and AI-powered applications.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Architecture](#architecture)
- [Security Layers](#security-layers)
- [Project Structure](#project-structure)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Project](#running-the-project)
- [Security Testing](#security-testing)
- [Security Limitations](#security-limitations)
- [Adapting to Other Databases](#adapting-to-other-databases)
- [Future Improvements](#future-improvements)

---

## Project Overview

Traditional Text-to-SQL applications allow an LLM to translate natural-language questions into SQL queries.

However, directly executing LLM-generated SQL introduces several risks:

- Unauthorized access to database tables.
- Exposure of sensitive columns.
- Destructive SQL operations.
- SQL injection and prompt-injection attempts.
- Expensive queries and resource exhaustion.
- Excessive data retrieval.

This project introduces a controlled execution architecture in which the LLM does not receive unrestricted database access.

Instead, generated SQL passes through multiple validation and access-control layers before execution.

**Core principle: The LLM generates SQL, but deterministic application-side controls decide whether that SQL can execute.**

## Problem Statement

An AI agent connected directly to a database may generate queries that:

1. Access tables outside its intended scope.
2. Retrieve confidential information.
3. Attempt INSERT, UPDATE, DELETE, or DDL operations.
4. Use restricted database functions.
5. Retrieve an excessive number of records.
6. Consume excessive database resources.

Relying only on prompt instructions is insufficient because LLM behavior is not a security boundary.

The objective is to enforce security independently of the model's decisions.

## Architecture

```text
                 User Question
                       |
                       v
                 LangChain Agent
                       |
             Available SQL Tools
                       |
          +------------+------------+
          |            |            |
          v            v            v
    List Allowed   Get Allowed   Query Checker
       Tables        Schema
          |            |            |
          +------------+------------+
                       |
                       v
              SQL Generation
                       |
                       v
                Safe SQL Tool
                       |
              SQL Validation
                       |
                       v
              Table Access Check
                       |
                       v
             Column Access Check
                       |
                       v
                Row Limit
                       |
                       v
             Read-Only Database
                       |
                       v
               Query Timeout
                       |
                       v
                Query Result
                       |
                       v
                 Agent Response
```

The architecture separates query generation from query authorization and execution.

The agent receives only the tools explicitly selected by the application. The original unrestricted SQL query and schema tools are not exposed to the agent.

## Security Layers

### 1. SQL Validation

**Module:** `sql_agent/sql_validator.py`

Uses SQLGlot to parse SQL into an Abstract Syntax Tree (AST).

The validator enforces a read-only query policy.

Implemented controls:

- Allows a single SELECT statement.
- Supports UNION, INTERSECT, and EXCEPT.
- Supports nested SELECT queries and CTEs.
- Rejects multiple SQL statements.
- Rejects DML and DDL operations.
- Rejects unsafe commands and SELECT INTO.
- Blocks selected restricted SQLite functions:
  - `load_extension`
  - `readfile`
  - `writefile`
  - `pragma_*` table-valued functions.

**Why it matters:** SQL validation prevents the agent from executing operations outside the application's permitted SQL policy.

**Important:** SQL parsing and AST validation are not a replacement for database permissions.

### 2. Database-Level Read-Only Access

**Module:** `sql_agent/safe_sql_tool.py`

The SQLite database is opened using read-only connection settings.

This provides a second enforcement layer beyond SQL validation.

Even if an unsafe write operation reaches the database connection, SQLite rejects the write attempt.

**Why it matters:** Application-side validation should not be the only mechanism protecting database integrity.

For production systems, use a dedicated database account with only the required read permissions.

### 3. Table-Level Access Control

**Module:** `sql_agent/schema_access.py`

Defines an explicit allowlist of accessible tables.

Current allowed tables:

- Artist
- Album
- Track
- Genre
- MediaType

The validator inspects table references in the SQL AST and rejects queries that reference unauthorized tables.

It also handles table references inside:

- JOIN operations.
- Subqueries.
- Common Table Expressions (CTEs).

**Why it matters:** A database may contain tables that are irrelevant or sensitive for a particular AI agent.

An explicit allowlist limits the accessible data scope.

### 4. Column-Level Access Control

**Module:** `sql_agent/column_access.py`

Restricts access to selected columns, even when their parent table is authorized.

Current restricted columns:

| Table | Restricted Columns |
|---|---|
| Track | Composer |
| Track | UnitPrice |

The validator checks column references in different query contexts, including:

- SELECT expressions.
- WHERE conditions.
- ORDER BY expressions.
- Subqueries.
- CTEs.
- Table-qualified wildcards.
- SELECT * operations.

A wildcard is rejected when it could expose restricted columns.

**Why it matters:** Table-level authorization alone cannot prevent sensitive-column exposure.

### 5. Restricted Schema Exposure

**Module:** `sql_agent/restricted_schema_tools.py`

The agent must not receive unrestricted database metadata.

This module provides controlled schema tools:

- `list_allowed_tables`
- `get_allowed_schema`

The schema tool:

- Exposes only authorized tables.
- Filters restricted columns.
- Exposes primary keys.
- Exposes only authorized foreign-key relationships.
- Rejects requests for unauthorized tables.

**Why it matters:** Restricting schema visibility reduces unnecessary information exposure and helps guide the LLM toward valid queries.

Schema filtering is an additional application-layer control, not a substitute for database permissions.

### 6. Maximum Row Limit

**Module:** `sql_agent/safe_sql_tool.py`

Implements a maximum result size of 100 rows.

The query is parsed and modified when necessary:

- Adds LIMIT 100 when no limit exists.
- Preserves limits of 100 or fewer.
- Reduces limits greater than 100 to 100.
- Rejects invalid or non-positive limits.

**Why it matters:** Limiting returned rows reduces excessive data retrieval and helps control response size.

**Limitation:** A result-row limit does not guarantee that the database performs only a small amount of work. Expensive joins, scans, and aggregations may still consume significant resources.

### 7. Query Execution Timeout

**Module:** `sql_agent/safe_sql_tool.py`

Implements a two-second SQLite query execution timeout using SQLAlchemy connection events and SQLite's progress handler.

The implementation:

1. Starts execution timing before the query.
2. Registers a SQLite progress handler.
3. Interrupts queries that exceed the configured execution threshold.
4. Removes the handler after execution or an error.

The timeout is designed to reduce the risk of excessively expensive queries.

**Important:** SQLite's progress handler is SQLite-specific and is not a strict deadline for every type of database wait, such as lock waiting.

Other database systems require their own timeout mechanisms.

---

## Project Structure

```text
LangChain SQL Agent/
│
├── sql_agent/
│   ├── __init__.py
│   ├── sql_validator.py
│   ├── schema_access.py
│   ├── column_access.py
│   ├── safe_sql_tool.py
│   └── restricted_schema_tools.py
│
├── tests/
│   ├── __init__.py
│   ├── access_control_edge_cases_test.py
│   ├── column_access_test.py
│   ├── extension_security_test.py
│   ├── final_integration_test.py
│   ├── readonly_database_test.py
│   ├── readonly_test.py
│   ├── restricted_schema_test.py
│   ├── row_limit_test.py
│   ├── safe_agent_test.py
│   ├── schema_access_test.py
│   ├── schema_integration_test.py
│   ├── security_tests.py
│   ├── sql_parser_test.py
│   ├── sql_validator_audit.py
│   ├── timeout_integration_test.py
│   ├── timeout_test.py
│   └── ...
│
├── scripts/
│   ├── importing.py
│   └── inspect_schema.py
│
├── data/
│   └── Chinook.db
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The actual database file is kept locally and excluded from Git.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| LangChain | Agent and tool orchestration |
| LangGraph | Agent execution framework |
| ChatOpenRouter | LLM integration |
| OpenRouter | Model API access |
| SQLAlchemy | Database connection and execution |
| SQLite | Sample relational database |
| SQLGlot | SQL parsing and AST inspection |
| python-dotenv | Environment variable management |

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd "LangChain SQL Agent"
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root.

Use `.env.example` as a template:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

Replace the placeholder with your own OpenRouter API key.

Never commit your real `.env` file or API credentials.

## Database Setup

This project uses the Chinook sample database.

Create a `data` directory in the project root and place the database file there:

```text
data/
└── Chinook.db
```

The database is intentionally excluded from the repository.

The database connection currently uses a local SQLite file. If you use another database location, update the connection configuration accordingly.

## Running the Project

Run commands from the project root with the virtual environment activated.

The safe agent integration test can be executed using:

```bash
python -m tests.safe_agent_test
```

Run individual security tests using:

```bash
python -m tests.sql_validator_audit
python -m tests.schema_access_test
python -m tests.column_access_test
python -m tests.restricted_schema_test
python -m tests.access_control_edge_cases_test
python -m tests.schema_integration_test
python -m tests.final_integration_test
python -m tests.timeout_integration_test
```

## Security Testing

The project includes unit-level and integration-level security tests.

Test coverage includes:

| Area | Verified Behavior |
|---|---|
| SQL validation | Allows valid read-only queries and rejects unsafe SQL |
| Set operations | Supports UNION, INTERSECT, and EXCEPT |
| Multiple statements | Rejects multiple SQL statements |
| Nested queries | Detects restricted operations in subqueries and CTEs |
| SQLite functions | Rejects selected restricted functions |
| Read-only database | Rejects write operations |
| Table access | Rejects unauthorized table references |
| Column access | Rejects restricted columns |
| Wildcard access | Rejects wildcards that could expose restricted columns |
| Schema filtering | Hides unauthorized tables and restricted columns |
| Row limiting | Enforces a maximum of 100 returned rows |
| Query timeout | Interrupts an expensive recursive query |
| Agent integration | Exposes only the intended SQL tools |

### Recorded Test Results

The following results were obtained during development:

| Test Suite | Result |
|---|---:|
| SQL Validator Audit | 23/23 passed |
| Schema Access Tests | 8/8 passed |
| Column Access Tests | 12/12 passed |
| Access Control Edge Cases | 7/7 passed |
| Schema Integration Tests | 6/6 passed |
| Final Safe SQL Integration | 7/7 passed |

Additional verification:

- Restricted schema scenarios were tested.
- The safe agent was tested with authorized and unauthorized requests.
- A prompt-injection attempt requesting restricted information was rejected during the tested scenario.
- The timeout integration test interrupted an expensive recursive query after approximately two seconds.
- A subsequent normal query succeeded, confirming that the timeout handler was cleaned up.

These are development test results, not a formal security certification or proof that every possible attack is prevented.

## Security Limitations

This project demonstrates practical defense-in-depth techniques, but it is not a complete production security solution.

Known limitations include:

### SQL Parser Limitations

SQLGlot provides dialect-aware SQL parsing, but SQL syntax and semantics vary between database systems.

A production deployment must configure and test the appropriate dialect.

### Table and Column Authorization

The current access-control implementation is based on SQL AST inspection and configured allowlists.

Complex database features, schema qualification, database-specific objects, and unusual SQL constructs require additional validation.

Application-side authorization should be reinforced with native database permissions.

### SQLite-Specific Controls

The current implementation uses:

- SQLite read-only connection mode.
- SQLite extension-loading restrictions.
- SQLite progress-handler timeout.

These mechanisms cannot be copied directly to other database engines.

### Prompt Injection

The agent prompt includes security instructions, but prompts are not a security boundary.

The actual authorization decisions must remain in deterministic application code and database permissions.

### Query Cost

A maximum row count and execution timeout reduce certain risks, but they do not replace database-level resource governance.

### Production Deployment

Before production use, additional controls may be required, including:

- Database-native least-privilege permissions.
- Strong connection and secret management.
- Authentication and user-specific authorization.
- Audit logging.
- Rate limiting.
- Monitoring and alerting.
- Query cost and resource governance.
- Adversarial security testing.

## Adapting to Other Databases

The security principles in this project are reusable, but the implementation details must be adapted to each database engine.

| Database | Read-Only Access | Query Timeout |
|---|---|---|
| SQLite | Read-only URI mode | Progress handler |
| PostgreSQL | Read-only role or transaction | `statement_timeout` |
| SQL Server | Database permissions and read-only access policies | Command timeout and resource governance |
| Oracle | Read-only user and object privileges | `python-oracledb` call timeout and Resource Manager |

For a different database:

1. Configure the SQLAlchemy connection.
2. Set the correct SQLGlot dialect.
3. Implement database-native least-privilege permissions.
4. Replace SQLite-specific timeout and extension controls.
5. Review database-specific functions and system objects.
6. Run the security test suite against the target database.
7. Verify the behavior of joins, CTEs, subqueries, views, and schema-qualified objects.

Do not assume that passing SQLite tests guarantees equivalent security on PostgreSQL, SQL Server, or Oracle.

## Future Improvements

Potential extensions include:

- Database-native role and permission integration.
- More comprehensive schema-qualified identifier validation.
- Additional dialect-specific security tests.
- Structured audit logging.
- Per-user access policies.
- Query complexity and cost controls.
- Automated adversarial testing.

These are potential improvements, not claims about currently implemented functionality.

---

## Key Takeaway

A secure Text-to-SQL system should never depend on the LLM to enforce its own permissions.

The model can generate queries, but deterministic validation, explicit access policies, database permissions, and resource controls must govern execution.

This project demonstrates how these principles can be combined into a practical LangChain SQL Agent architecture.