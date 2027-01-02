import os
import re
import uuid
import requests
import pandas as pd

class ETLTools:
    def __init__(self):
        pass
    def extract_load(self,url:str,output_folder:str,format:str):
        """
        This tool extracts the data from the API (url) and loads it into the desired location (output_folder).

        Args:
            url (str): The API endpoint from which to extract the data.
            output_folder (str): The folder where the extracted data will be saved.
            format (str): The format of the file that should be extracted and kept inside the folder (output_folder).

        Returns:
            str: A message indicating the success or failure of the operation.
        """

        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        output_folder=os.path.join(project_root,output_folder)
        try:
            response=requests.get(url)
            response.raise_for_status()
            data=response.json()

            random_uuid = str(uuid.uuid4())
            file_name=os.path.join(output_folder,f"extracted_data_{random_uuid}.{format}")
            os.makedirs(output_folder,exist_ok=True)

            df=pd.json_normalize(data["products"])
            if format=="csv":
                df.to_csv(file_name,index=False)
            elif format=="json":
                df.to_json(file_name,orient="records",lines=True)
            elif format=="parquet":
                df.to_parquet(file_name,index=False)
            else:
                return f"Unsupported format:{format}"
            return f"Data successfully extracted and saved to {file_name}"
        
        except requests.exceptions.RequestException as e:
            return f"Failed to extract data: {e}"

    def transform_load_context(self,file_path:str):
        """
        This tool provides the context of the data from a specified file (file_path)

        Args:
            file_path (str): The path to the file containing data to be transformed.

        Returns:
            str: Top 3 rows of the loaded data
        """
        file_extension=os.path.splitext(file_path)[1].lower()
        df=None
        if file_extension==".csv":
            df=pd.read_csv(file_path)
        elif file_extension==".json":
            df=pd.read_json(file_path,lines=True)
        elif file_extension==".parquet":
            df=pd.read_parquet(file_path)
        else:
            return f"Unsupported format:{file_extension}"

        top_3_rows=str(df.head(3))
        return top_3_rows

    def execute_code(self,code:str):
        """
        This function executes the provided code and returns the output.

        Args:
            code (str): The code to be executed.

        Returns:
            str: The output of the executed code or error message if execution fails.
        """
        try:
            exec(code)
            return "Code Executed Successfully"
        except Exception as e:
            return f"Failed to execute the code. {e}"

    def clean_generated_code(self,code: str) -> str:
        code = code.strip()
        code = re.sub(r"^```(?:python|py)?\s*", "", code, flags=re.IGNORECASE)
        code = re.sub(r"\s*```$", "", code)
        return code.strip()

if __name__ == "__main__":
    obj=ETLTools()
    #print(obj.extract_load("https://pokeapi.co/api/v2/pokemon/","data/extract","csv"))
    path="C:/Users/Tapan Kumar/Documents/AI Data Agent/src/ai_data_agent/data/extract/extracted_data_1bed69c8-f277-42f1-9280-c6dba8a81fb2.csv"
    print(obj.transform_load_context(path))