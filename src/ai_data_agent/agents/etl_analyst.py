from dotenv import load_dotenv
from ..prompts.etl_analyst_prompt import ETL_PROMPT
from ..prompts.etl_react_agent_prompt import ETL_AGENT_PROMPT
from ..models.schema import ETLAnalystAgentSchema
from ..utils.llm_choice import get_llm
from langchain.tools import tool
from langchain_core.messages import HumanMessage,AIMessage,ToolMessage
from ..utils.etl_tools import ETLTools
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph,START,END
load_dotenv()

@tool
def extract_load_tool(url:str,output_folder:str,format:str):
    """
    This tool extracts the data from the API (url) and loads it into the desired location (output_folder).

    Args:
        url (str): The API endpoint from which to extract the data.
        output_folder (str): The folder where the extracted data will be saved.
        format (str): The format of the file that should be extracted and kept inside the folder (output_folder).

    Returns:
        str: A message indicating the success or failure of the operation.
    """
    etl_tools=ETLTools()
    return etl_tools.extract_load(url,output_folder,format)

@tool
def transform_load_tool(input_file_path:str,output_folder:str,output_format:str,user_question:str):
    """
    This tool trandforms the data from the specified file (input_file_path) and loads it into the desired location (output_folder).

    Args:
        input_file_path (str): The path to the file containing data to be transformed.
        output_folder (str): The folder where the transformed data will be saved.
        output_format (str): The format in which to save the transformed data (csv, json, parquet).
        user_question (str): The question a user asks the ETL Analyst Agent.

    Returns:
        str: A message returning success or failure of the operation.
    """

    etl_tools=ETLTools()
    top_3_rows=etl_tools.transform_load_context(input_file_path)
    llm = get_llm("high")

    chain = ETL_PROMPT | llm | StrOutputParser()

    generated_code = chain.invoke({
        "file_path": input_file_path,
        "output_folder": output_folder,
        "user_question": user_question,
        "top_3_rows": top_3_rows
    })
    pandas_code=etl_tools.clean_generated_code(generated_code)
    result=etl_tools.execute_code(pandas_code)
    return f"The data is transformed and saved at {output_folder} in {output_format} format. \n\n Pandas code executed: \n {pandas_code} \n\n Execution result: \n {result}"

tools=[extract_load_tool,transform_load_tool]

llm=get_llm("high")
llm_bind=llm.bind_tools(tools)

def llm_node(state: ETLAnalystAgentSchema):
    messages=state.messages
    chain= ETL_AGENT_PROMPT | llm_bind
    final_answer=chain.invoke({
        "messages":messages
    })
    state.messages=messages+[final_answer]
    return state

def tool_node(state: ETLAnalystAgentSchema):
    tool_calls = state.messages[-1].tool_calls
    tools_by_name={tool.name:tool for tool in tools}
    tools_results=[]
    for tool_call in tool_calls:
        tool=tools_by_name[tool_call['name']]
        observation=tool.invoke(tool_call['args'])
        tools_results.append(ToolMessage(content=observation, tool_call_id=tool_call['id']))
    state.messages+=tools_results
    return state

etl_agent_graph=StateGraph(ETLAnalystAgentSchema)
etl_agent_graph.add_node("llm_node",llm_node)
etl_agent_graph.add_node("tool_node",tool_node)

etl_agent_graph.add_edge(START,"llm_node")
def is_tool_call(state: ETLAnalystAgentSchema):
    tool_calls = state.messages[-1].tool_calls
    if tool_calls:
        return "tool_node"
    else:
        return "end"
etl_agent_graph.add_conditional_edges("llm_node",is_tool_call,{
    "tool_node":"tool_node",
    "end":END
})
etl_agent_graph.add_edge("tool_node","llm_node")

if __name__=="__main__":
    etl_agent=etl_agent_graph.compile()
    response = etl_agent.invoke({
        "messages": [
            HumanMessage(content=r"""
            Read the CSV file at:
            C:\Users\Tapan Kumar\Documents\AI Data Agent\src\ai_data_agent\data\extract\extracted_data_f4aab317-c4d5-4ff1-8237-bf8673dbee69.csv

            Filter products with rating >= 4 and create a discounted_price
            column using price and discountPercentage.

            Save the transformed CSV in:
            C:\Users\Tapan Kumar\Documents\AI Data Agent\src\ai_data_agent\data\transform
            """)
        ]
    })
    print(response)
