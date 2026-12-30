import os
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

            df=pd.json_normalize(data["results"])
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
if __name__ == "__main__":
    obj=ETLTools()
    print(obj.extract_load("https://pokeapi.co/api/v2/pokemon/","data/extract","csv"))