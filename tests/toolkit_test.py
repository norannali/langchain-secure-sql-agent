from dotenv import load_dotenv

from langchain_openrouter import ChatOpenRouter
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit

# 1. Load API Key
load_dotenv()

# 2. Initialize LLM
llm = ChatOpenRouter(
    model="openai/gpt-4o-mini",
    temperature=0,
    max_tokens=2048
)

# 3. Connect to Database
db = SQLDatabase.from_uri(
    "sqlite:///data/Chinook.db",
    sample_rows_in_table_info=2
)

# 4. Create SQL Toolkit
toolkit = SQLDatabaseToolkit(
    db=db,
    llm=llm
)

# 5. Get available tools
tools = toolkit.get_tools()

# 6. Display tools
print("\nAvailable SQL Tools:\n")

for tool in tools:
    print(f"Tool Name: {tool.name}")
    print(f"Description: {tool.description}")
    print(f"args_schema :{tool.args_schema}")
    print("-" * 60)
