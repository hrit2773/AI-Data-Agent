from .datalakeutils import DataLakeStorage
import boto3

class AWSDataLake(DataLakeStorage):
    def __init__(self,aws_access_key:str,aws_secret_key:str,region:str):
        self.aws_access_key=aws_access_key
        self.aws_secret_key=aws_secret_key
        self.region=region
        self.s3_client=boto3.client(
            's3',
            aws_access_key=aws_access_key,
            aws_secret_key=aws_secret_key,
            region=region
        )
