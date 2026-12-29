import psycopg2
import os
from dotenv import load_dotenv
load_dotenv()
class DatabaseUtil:
    def __init__(self,db_config):
        self.db_config=db_config
        try:
            self.connection=psycopg2.connect(**db_config)
        except Exception as e:
            print(f"Error connecting to the database: {e}")
            self.connection=None
    def schema_details(self,schema_name):
        try:
            connection=self.connection
            cursor=connection.cursor()
            schema_info_context=f"DatabaseSchema: {schema_name}\n"
            cursor.execute("select table_name from information_schema.tables where table_schema=%s;",(schema_name,))
            tables_list=cursor.fetchall()
            for table in tables_list:
                table_name=table[0]
                schema_info_context=f"{schema_info_context}\nTable: {table_name}\n"
                cursor.execute("select column_name,data_type from information_schema.columns where table_name=%s;",(table_name,))
                columns_list=cursor.fetchall()
                for column in columns_list:
                    c_name=column[0]
                    d_type=column[1]
                    schema_info_context=f"{schema_info_context} Column: {c_name}, Data_type: {d_type}\n"
                cursor.execute(f"select * from {schema_name}.{table_name} limit 5;")
                sample_data=cursor.fetchall()
                for row in sample_data:
                    schema_info_context=f"{schema_info_context}   {row}\n"
        except Exception as e:
            print(f"Error fetching schema_details: {e}")
            schema_info_context=f"Error fetching schema_details: {e}"
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        return schema_info_context
    def execute_query(self,query):
        try:
            connection=self.connection
            cursor=connection.cursor()
            cursor.execute(query)
            result=cursor.fetchall()
            return str(result)
        except Exception as e:
            print(f"Error executing query: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

DB_CONFIG = {
    "host": os.environ['DB_HOST'],
    "port": int(os.environ['DB_PORT']),
    "database": os.environ['DB_NAME'],
    "user": os.environ['DB_USER'],
    "password": os.environ['DB_PASSWORD'],
}
obj=DatabaseUtil(DB_CONFIG)
result=obj.schema_details('public')
with open("test_schema.txt","w") as f:
    f.write(result)