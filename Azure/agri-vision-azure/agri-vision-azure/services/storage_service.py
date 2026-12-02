"""Leaf image storage service with Azure Blob Storage and local disk fallback."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from config import AppConfig, LOCAL_UPLOADS_DIR


@dataclass
class StorageResult:
    """Metadata returned after persisting an uploaded leaf photograph."""

    blob_name: str
    local_path: str
    cloud_url: str | None
    storage_backend: str


class LeafStorageService:
    """Stores and retrieves uploaded leaf photographs across Azure Blob Storage or local disk."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._blob_service_client = None
        if self.config.has_azure_blob:
            try:
                from azure.storage.blob import BlobServiceClient  # type: ignore

                self._blob_service_client = BlobServiceClient.from_connection_string(
                    self.config.azure_storage_connection_string
                )
                container_client = self._blob_service_client.get_container_client(
                    self.config.azure_blob_container_name
                )
                if not container_client.exists():
                    container_client.create_container()
            except Exception:
                self._blob_service_client = None

    @property
    def is_azure_active(self) -> bool:
        return self._blob_service_client is not None

    def save_image(
        self,
        image_bytes: bytes,
        farmer_id: str,
        crop_hint: str,
        extension: str = "png",
    ) -> StorageResult:
        """Persist leaf image bytes locally and optionally upload to Azure Blob Storage."""
        safe_farmer = "".join(c if c.isalnum() or c in "-_" else "_" for c in farmer_id) or "guest"
        safe_crop = "".join(c if c.isalnum() or c in "-_" else "_" for c in crop_hint.lower()) or "auto"
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        unique_id = uuid.uuid4().hex[:8]
        ext = extension.lstrip(".").lower() or "png"
        blob_name = f"{safe_farmer}/{safe_crop}/{timestamp}_{unique_id}.{ext}"

        local_file = LOCAL_UPLOADS_DIR / blob_name
        local_file.parent.mkdir(parents=True, exist_ok=True)
        local_file.write_bytes(image_bytes)

        cloud_url: str | None = None
        backend = "Local Disk Storage"

        if self._blob_service_client is not None:
            try:
                blob_client = self._blob_service_client.get_blob_client(
                    container=self.config.azure_blob_container_name,
                    blob=blob_name,
                )
                blob_client.upload_blob(image_bytes, overwrite=True)
                cloud_url = blob_client.url
                backend = f"Azure Blob Storage ({self.config.azure_blob_container_name})"
            except Exception:
                cloud_url = None
                backend = "Local Disk Storage (Azure Blob fallback)"

        return StorageResult(
            blob_name=blob_name,
            local_path=str(local_file),
            cloud_url=cloud_url,
            storage_backend=backend,
        )

    def load_image_bytes(self, blob_name: str, local_path: str | None = None) -> bytes | None:
        """Load image bytes from local cache first, then Azure Blob Storage if needed."""
        if local_path:
            candidate = Path(local_path)
            if candidate.exists():
                return candidate.read_bytes()

        cache_candidate = LOCAL_UPLOADS_DIR / blob_name
        if cache_candidate.exists():
            return cache_candidate.read_bytes()

        if self._blob_service_client is not None and blob_name:
            try:
                blob_client = self._blob_service_client.get_blob_client(
                    container=self.config.azure_blob_container_name,
                    blob=blob_name,
                )
                return blob_client.download_blob().readall()
            except Exception:
                return None
        return None
