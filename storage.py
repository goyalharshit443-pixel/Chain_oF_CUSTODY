"""
Abstract storage layer supporting multiple backends (local, S3, Azure)
"""

import os
import io
from abc import ABC, abstractmethod
from typing import BinaryIO, Optional


class StorageBackend(ABC):
    """Abstract base class for storage backends"""
    
    @abstractmethod
    def upload_file(self, file_path: str, remote_path: str) -> str:
        """Upload file and return remote path/URL"""
        pass
    
    @abstractmethod
    def download_file(self, remote_path: str, local_path: str) -> None:
        """Download file from remote storage"""
        pass
    
    @abstractmethod
    def get_file_stream(self, remote_path: str) -> BinaryIO:
        """Get file as stream for download"""
        pass
    
    @abstractmethod
    def delete_file(self, remote_path: str) -> bool:
        """Delete file from remote storage"""
        pass
    
    @abstractmethod
    def file_exists(self, remote_path: str) -> bool:
        """Check if file exists"""
        pass


class LocalStorageBackend(StorageBackend):
    """Local filesystem storage"""
    
    def __init__(self, storage_path: str):
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
    
    def upload_file(self, file_path: str, remote_path: str) -> str:
        """Upload file to local storage"""
        dest_path = os.path.join(self.storage_path, remote_path)
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with open(file_path, 'rb') as src:
            with open(dest_path, 'wb') as dst:
                dst.write(src.read())
        return dest_path
    
    def download_file(self, remote_path: str, local_path: str) -> None:
        """Download file from local storage"""
        src_path = os.path.join(self.storage_path, remote_path)
        with open(src_path, 'rb') as src:
            with open(local_path, 'wb') as dst:
                dst.write(src.read())
    
    def get_file_stream(self, remote_path: str) -> BinaryIO:
        """Get file stream"""
        return open(os.path.join(self.storage_path, remote_path), 'rb')
    
    def delete_file(self, remote_path: str) -> bool:
        """Delete file"""
        file_path = os.path.join(self.storage_path, remote_path)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    
    def file_exists(self, remote_path: str) -> bool:
        """Check if file exists"""
        return os.path.exists(os.path.join(self.storage_path, remote_path))


class S3StorageBackend(StorageBackend):
    """AWS S3 storage backend"""
    
    def __init__(self, bucket_name: str, access_key: str, secret_key: str, region: str = 'us-east-1'):
        try:
            import boto3
        except ImportError:
            raise ImportError("boto3 required for S3 storage. Install with: pip install boto3")
        
        self.bucket_name = bucket_name
        self.s3_client = boto3.client(
            's3',
            region_name=region,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
    
    def upload_file(self, file_path: str, remote_path: str) -> str:
        """Upload file to S3"""
        try:
            self.s3_client.upload_file(file_path, self.bucket_name, remote_path)
            return f"s3://{self.bucket_name}/{remote_path}"
        except Exception as e:
            raise Exception(f"S3 upload failed: {str(e)}")
    
    def download_file(self, remote_path: str, local_path: str) -> None:
        """Download file from S3"""
        try:
            self.s3_client.download_file(self.bucket_name, remote_path, local_path)
        except Exception as e:
            raise Exception(f"S3 download failed: {str(e)}")
    
    def get_file_stream(self, remote_path: str) -> io.BytesIO:
        """Get file stream from S3"""
        try:
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=remote_path)
            return io.BytesIO(response['Body'].read())
        except Exception as e:
            raise Exception(f"S3 stream failed: {str(e)}")
    
    def delete_file(self, remote_path: str) -> bool:
        """Delete file from S3"""
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=remote_path)
            return True
        except Exception as e:
            raise Exception(f"S3 delete failed: {str(e)}")
    
    def file_exists(self, remote_path: str) -> bool:
        """Check if file exists in S3"""
        try:
            self.s3_client.head_object(Bucket=self.bucket_name, Key=remote_path)
            return True
        except:
            return False


class AzureStorageBackend(StorageBackend):
    """Azure Blob Storage backend"""
    
    def __init__(self, connection_string: str, container_name: str):
        try:
            from azure.storage.blob import BlobServiceClient
        except ImportError:
            raise ImportError("azure-storage-blob required. Install with: pip install azure-storage-blob")
        
        self.connection_string = connection_string
        self.container_name = container_name
        self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self.container_client = self.blob_service_client.get_container_client(container_name)
    
    def upload_file(self, file_path: str, remote_path: str) -> str:
        """Upload file to Azure Blob"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name, 
                blob=remote_path
            )
            with open(file_path, 'rb') as data:
                blob_client.upload_blob(data, overwrite=True)
            return f"azure://{self.container_name}/{remote_path}"
        except Exception as e:
            raise Exception(f"Azure upload failed: {str(e)}")
    
    def download_file(self, remote_path: str, local_path: str) -> None:
        """Download file from Azure Blob"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            with open(local_path, 'wb') as file:
                file.write(blob_client.download_blob().readall())
        except Exception as e:
            raise Exception(f"Azure download failed: {str(e)}")
    
    def get_file_stream(self, remote_path: str) -> io.BytesIO:
        """Get file stream from Azure"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            return io.BytesIO(blob_client.download_blob().readall())
        except Exception as e:
            raise Exception(f"Azure stream failed: {str(e)}")
    
    def delete_file(self, remote_path: str) -> bool:
        """Delete file from Azure"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            blob_client.delete_blob()
            return True
        except Exception as e:
            raise Exception(f"Azure delete failed: {str(e)}")
    
    def file_exists(self, remote_path: str) -> bool:
        """Check if file exists in Azure"""
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            blob_client.get_blob_properties()
            return True
        except:
            return False


def get_storage_backend(config) -> StorageBackend:
    """Factory function to get appropriate storage backend"""
    storage_type = config.STORAGE_TYPE.lower()
    
    if storage_type == 's3':
        return S3StorageBackend(
            bucket_name=config.AWS_S3_BUCKET,
            access_key=config.AWS_ACCESS_KEY_ID,
            secret_key=config.AWS_SECRET_ACCESS_KEY,
            region=config.AWS_S3_REGION
        )
    elif storage_type == 'azure':
        return AzureStorageBackend(
            connection_string=config.AZURE_STORAGE_CONNECTION_STRING,
            container_name=config.AZURE_CONTAINER_NAME
        )
    else:  # default to local
        return LocalStorageBackend(config.LOCAL_STORAGE_PATH)
