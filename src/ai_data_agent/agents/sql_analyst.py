import os
from dotenv import load_dotenv

from ..prompts.sql_final_answer_prompt import FINAL_ANSWER_PROMPT
from ..models.schema import AgentSchema, JudgeSchema
from ..utils.llm_choice import get_llm
from langchain.messages import HumanMessage,AIMessage
from ..utils.database import DatabaseUtil
from langchain_core.output_parsers import StrOutputParser
from ..prompts.sql_generator_prompt import SQL_GENERATOR_PROMPT
from ..prompts.sql_judge_prompt import SQL_JUDGE_PROMPT
from langgraph.graph import StateGraph,START,END
load_dotenv()

def curate_question(state: AgentSchema) -> AgentSchema:
    user_question=state.user_question
    llm=get_llm("low")
    response=llm.invoke(f"Curate the following question: {user_question}")
    state.curated_ques=response.content
    state.messages+=([HumanMessage(content=response.content)])
    return state

def generate_sql(state: AgentSchema) -> AgentSchema:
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
    state.schema_info=schema_info
    state.generated_sql_query=generated_sql_query.strip()
    return state

def is_safe_sql(state: AgentSchema) -> AgentSchema:
    sql_query=state.generated_sql_query
    llm=get_llm('medium')
    llm_judge=llm.with_structured_output(JudgeSchema)
    chain= SQL_JUDGE_PROMPT | llm_judge
    response=chain.invoke({
        "sql_query": sql_query
    }).model_dump()
    state.is_safe=response['answer']
    state.comments=response['comments']
    return state

def cancelled_sql(state: AgentSchema) -> AgentSchema:
    comments=state.comments
    state.final_answer= f"The generated SQL query was deemed unsafe to execute. The reason provided by the judge is: {comments}. Therfore the SQL query will not be executed."
    state.messages+=([AIMessage(content=state.final_answer)])
    return state

def execute_sql(state: AgentSchema) -> AgentSchema:
    sql_query=state.generated_sql_query
    conn_details = {
        "host": os.environ['DB_HOST'],
        "port": int(os.environ['DB_PORT']),
        "database": os.environ['DB_NAME'],
        "user": os.environ['DB_USER'],
        "password": os.environ['DB_PASSWORD'],
    }
    obj=DatabaseUtil(conn_details)
    result=obj.execute_query(sql_query)
    state.sql_query_generated_result=result
    return state

def respond_final_answer(state: AgentSchema) -> AgentSchema:
    llm=get_llm('low')
    chain = FINAL_ANSWER_PROMPT | llm | StrOutputParser()

    response = chain.invoke({
        "curated_question": state.curated_ques,
        "execution_result": state.sql_query_generated_result
    })

    state.final_answer = response
    state.messages+=([AIMessage(content=response)])
    return state

sql_agent_graph=StateGraph(AgentSchema)
sql_agent_graph.add_node(curate_question,name="curate_question")
sql_agent_graph.add_node(generate_sql,name="generate_sql")
sql_agent_graph.add_node(is_safe_sql,name="is_safe_sql")
sql_agent_graph.add_node(cancelled_sql,name="cancelled_sql")
sql_agent_graph.add_node(execute_sql,name="execute_sql")
sql_agent_graph.add_node(respond_final_answer,name="respond_final_answer")

def is_safe_sql_edge(state: AgentSchema) -> str:
    is_safe=state.is_safe
    return is_safe.lower()

sql_agent_graph.add_edge(START,"curate_question")
sql_agent_graph.add_edge("curate_question","generate_sql")
sql_agent_graph.add_edge("generate_sql","is_safe_sql")
sql_agent_graph.add_conditional_edges("is_safe_sql",is_safe_sql_edge,{
    "yes":"execute_sql",
    "no":"cancelled_sql"
})

sql_agent_graph.add_edge("execute_sql","respond_final_answer")
sql_agent_graph.add_edge("cancelled_sql",END)
sql_agent_graph.add_edge("respond_final_answer",END)


if __name__=="__main__":
    sql_analyst_agent=sql_agent_graph.compile()
    from IPython.display import display,Image
    img=Image(sql_analyst_agent.get_graph().draw_mermaid_png())
    with open("sql_analyst_graph.png","wb") as f:
        f.write(img.data)


    input_schema: AgentSchema={
        "messages":[],
        "user_question":"What are the different types of payment methods we have in the database",
        "curated_question":"",
        "schema_info":"",
        "is_safe":"No",
        "generated_sql_query":"",
        "comments":"",
        "sql_query_generated_result":"",
        "final_answer":""
    }

    sql_analyst_response=sql_analyst_agent.invoke(input_schema)
    print(sql_analyst_response)

