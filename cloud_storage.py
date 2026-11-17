import os
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

from database import initialize_database

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "sales.csv"

ACCOUNT_NAME = os.environ["AZURE_STORAGE_ACCOUNT_NAME"]
CONTAINER_NAME = os.environ["AZURE_STORAGE_CONTAINER"]

ACCOUNT_URL = (
    f"https://{ACCOUNT_NAME}.blob.core.windows.net"
)


def get_blob_client():
    credential = DefaultAzureCredential(
        exclude_interactive_browser_credential=True
    )

    service = BlobServiceClient(
        account_url=ACCOUNT_URL,
        credential=credential
    )

    return service.get_blob_client(
        container=CONTAINER_NAME,
        blob="sales.csv"
    )


def upload_sales():
    """Upload the local CSV to Azure Blob Storage."""

    blob = get_blob_client()

    with open(CSV_PATH, "rb") as data:
        blob.upload_blob(data, overwrite=True)

    print("Sales dataset uploaded successfully!")


def download_sales():
    """Download the cloud CSV and rebuild SQLite."""

    blob = get_blob_client()

    CSV_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Download to a temporary file first
    temporary_path = CSV_PATH.with_suffix(".csv.tmp")

    try:
        with open(temporary_path, "wb") as file:
            stream = blob.download_blob()
            stream.readinto(file)

        temporary_path.replace(CSV_PATH)

    finally:
        temporary_path.unlink(missing_ok=True)

    initialize_database()

    print("Cloud dataset synchronized successfully!")


if __name__ == "__main__":
    download_sales()