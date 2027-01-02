from abc import ABC, abstractmethod
from typing import Any

class DataLakeStorage(ABC):

    # ------------------------------
    # FILE OPERATIONS
    # ------------------------------

    @abstractmethod
    def upload_file(self, local_path: str, bucket: str,destination_path: str, overwrite: bool = False) -> None:
        pass

    @abstractmethod
    def download_file(self, bucket: str, source_path: str,local_path: str) -> None:
        pass

    @abstractmethod
    def copy_file(
        self, source_bucket: str, source_path: str,
        destination_bucket: str, destination_path: str,
        overwrite: bool = False
    ) -> None:
        pass

    @abstractmethod
    def move_file(
        self, source_bucket: str, source_path: str,
        destination_bucket: str, destination_path: str,
        overwrite: bool = False
    ) -> None:
        pass

    @abstractmethod
    def delete_file(self, bucket: str, path: str) -> None:
        pass

    # ------------------------------
    # DIRECTORY OPERATIONS
    # ------------------------------

    @abstractmethod
    def list_files(
        self, bucket: str, path: str = "",
        recursive: bool = True
    ) -> list[dict[str, Any]]:
        pass

    @abstractmethod
    def create_directory(
        self, bucket: str, path: str
    ) -> None:
        pass

    # ------------------------------
    # METADATA & VALIDATION
    # ------------------------------

    @abstractmethod
    def get_file_metadata(
        self, bucket: str, path: str
    ) -> dict[str, Any]:
        pass

    @abstractmethod
    def file_exists(
        self, bucket: str, path: str
    ) -> bool:
        pass

    # ------------------------------
    # CONTAINER OPERATIONS
    # ------------------------------

    @abstractmethod
    def create_bucket(self, name: str) -> None:
        pass

    @abstractmethod
    def list_buckets(self) -> list[str]:
        pass