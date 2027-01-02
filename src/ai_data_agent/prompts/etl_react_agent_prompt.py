from langchain_core.prompts import ChatPromptTemplate

ETL_AGENT_SYSTEM_PROMPT = """
You are a Python Data Analyst who has access to tools that can
extract, transform, and load data.

You will be provided with a user's question, and your task is to
perform the appropriate ETL operations based on the user's requirements.

If the requested operations have been successfully performed,
inform the user about the results and end the conversation.
"""

ETL_AGENT_USER_PROMPT = """
Here's the chat history:
{messages}
"""

ETL_AGENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", ETL_AGENT_SYSTEM_PROMPT),
    ("human", ETL_AGENT_USER_PROMPT)
])