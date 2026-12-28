from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter
import os

# Load API key from .env
load_dotenv()

# Initialize the LLM
llm = ChatOpenRouter(
    model="openai/gpt-4o-mini",
     api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0,
    max_tokens=2048
)

# Send a test message
response = llm.invoke(
    "Explain what a SQL database is in two sentences."
)

print("LLM Response:")
print(response.content)

