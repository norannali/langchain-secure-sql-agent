from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit

load_dotenv()

llm = ChatOpenRouter(
    model="openai/gpt-4o-mini",
    temperature=0,
    max_tokens=2048
)

db = SQLDatabase.from_uri(
    "sqlite:///data/Chinook.db"
)

toolkit = SQLDatabaseToolkit(db=db, llm=llm)

tools = {tool.name: tool for tool in toolkit.get_tools()}

# 1. List tables
print("\n1. LIST TABLES")
print(tools["sql_db_list_tables"].invoke({}))

# 2. Inspect schema
print("\n2. INSPECT SCHEMA")
print(
    tools["sql_db_schema"].invoke({
        "table_names": "Artist, Album"
    })
)

# 3. Check SQL query
print("\n3. CHECK QUERY")
#query = "SELECT Name FROM Artist LIMIT 5"
query = """
SELECT
    ar.Name AS ArtistName,
    COUNT(t.TrackId) AS TrackCount
FROM Artist ar
JOIN Album al
    ON ar.ArtistId = al.ArtistId
JOIN Track t
    ON al.AlbumId = t.AlbumId
GROUP BY ar.ArtistId, ar.Name
ORDER BY TrackCount DESC
LIMIT 5;
"""

print(tools["sql_db_query"].invoke({"query": query}))
print(
    tools["sql_db_query_checker"].invoke({
        "query": query
    })
)

# 4. Execute SQL query
print("\n4. EXECUTE QUERY")
print(
    tools["sql_db_query"].invoke({
        "query": query
    })
)
