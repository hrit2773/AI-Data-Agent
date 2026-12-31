import os
from dotenv import load_dotenv
from ..prompts.etl_analyst_prompt import ETL_PROMPT
from ..models.schema import ETLAnalystAgentSchema
from ..utils.llm_choice import get_llm
from langchain.tools import tool
from langchain.messages import HumanMessage,AIMessage,ToolMessage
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