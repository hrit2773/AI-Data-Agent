import os
from dotenv import load_dotenv
from ..models.schema import AgentSchema
from ..utils.llm_choice import get_llm
from langchain.messages import HumanMessage
from ..utils.database import DatabaseUtil
from langchain_core.output_parsers import StrOutputParser
from ..prompts.sql_generator_prompt import SQL_GENERATOR_PROMPT
load_dotenv()

def curate_question(state: AgentSchema) -> AgentSchema:
    user_question=state.user_question
    llm=get_llm("low")
    response=llm.invoke(f"Curate the following question: {user_question}")
    state.curated_ques=response
    state.messages+=([HumanMessage(content=response)])
    return state

def prompt_query_context(state: AgentSchema) -> AgentSchema:
    curated_ques=state.curated_ques
    conn_details = {
        "host": os.environ['DB_HOST'],
        "port": int(os.environ['DB_PORT']),
        "database": os.environ['DB_NAME'],
        "user": os.environ['DB_USER'],
        "password": os.environ['DB_PASSWORD'],
    }
    obj=DatabaseUtil(conn_details)
    schema_info=obj.schema_details("public")
    llm=get_llm("medium")
    chain= SQL_GENERATOR_PROMPT | llm | StrOutputParser()
    generated_sql_query=chain.invoke({
        "curated_question": curated_ques,
        "schema_info": schema_info,
    })

    return {
        "schema_info": schema_info,
        "generated_sql_query": generated_sql_query.strip()
    }