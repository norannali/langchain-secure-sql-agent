from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain.agents import create_agent

load_dotenv()

# 1. Initialize the LLM
llm = ChatOpenRouter(
    model="openai/gpt-4o-mini",
    temperature=0,
    max_tokens=2048
)

# 2. Connect to the database
db = SQLDatabase.from_uri(
    "sqlite:///data/Chinook.db",
    sample_rows_in_table_info=2
)

# 3. Create SQL tools
toolkit = SQLDatabaseToolkit(
    db=db,
    llm=llm
)

tools = toolkit.get_tools()

# 4. Create the SQL Agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
    You are a SQL database assistant.

    Your job is to answer questions about the database.

    Before writing SQL:
    - Inspect the relevant tables.
    - Understand their columns and relationships.

    When generating SQL:
    - Use only SELECT queries.
    - Never modify or delete database records.
    - Use the query checker before executing SQL.
    - Limit results when appropriate.

    Explain the final answer clearly.
    """
)

# 5. Ask a question

question = """
Find the top 5 artists by total number of tracks.

You must:
- Inspect all relevant table schemas.
- Follow the actual foreign key relationships.
- Use intermediate tables when necessary.
- Do not assume that Artist and Track have a direct relationship.
- Count tracks for each artist.
- Sort the results in descending order.
"""
result = agent.invoke({
    "messages": [
        {"role": "user", "content": question}
    ]
})

print("\nAgent Answer:\n")
print("\n=== Agent Execution Trace ===\n")

for i, message in enumerate(result["messages"]):

    print(f"\nMessage {i + 1}")
    print("Type:", message.type)

    # Check whether the LLM requested a tool
    if getattr(message, "tool_calls", None):
        print("Tool Calls:")
        for tool_call in message.tool_calls:
            print("Tool Name:", tool_call["name"])
            print("Tool Arguments:", tool_call["args"])

    # Show tool execution results
    if message.type == "tool":
        print("Executed Tool:", message.name)
        print("Tool Result:", message.content)

    # Show the final AI response
    if message.type == "ai" and message.content:
        print("AI Response:", message.content)
