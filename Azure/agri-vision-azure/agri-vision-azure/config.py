

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOCAL_UPLOADS_DIR = DATA_DIR / "uploads"
LOCAL_DB_PATH = DATA_DIR / "crop_advisory.db"
SAMPLES_DIR = BASE_DIR / "data" / "samples"


def _load_dotenv_file(env_path: Path) -> None:
   
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_dotenv_file(BASE_DIR / ".env")


def _try_load_keyvault_secrets(vault_url: str) -> dict[str, str]:
   
    if not vault_url:
        return {}
    try:
        from azure.identity import DefaultAzureCredential  # type: ignore
        from azure.keyvault.secrets import SecretClient  # type: ignore
    except ImportError:
        return {}

    secret_map = {
        "AZURE-ML-ENDPOINT-URL": "AZURE_ML_ENDPOINT_URL",
        "AZURE-ML-API-KEY": "AZURE_ML_API_KEY",
        "AZURE-STORAGE-CONNECTION-STRING": "AZURE_STORAGE_CONNECTION_STRING",
        "AZURE-SQL-CONNECTION-STRING": "AZURE_SQL_CONNECTION_STRING",
    }
    loaded: dict[str, str] = {}
    try:
        credential = DefaultAzureCredential()
        client = SecretClient(vault_url=vault_url, credential=credential)
        for kv_name, env_name in secret_map.items():
            if not os.getenv(env_name):
                try:
                    secret = client.get_secret(kv_name)
                    if secret.value:
                        os.environ[env_name] = secret.value
                        loaded[env_name] = secret.value
                except Exception:
                    continue
    except Exception:
        return {}
    return loaded


@dataclass
class AppConfig:
   

    app_mode: str = field(default_factory=lambda: os.getenv("APP_MODE", "auto").lower())
    app_env: str = field(default_factory=lambda: os.getenv("APP_ENV", "development"))

    azure_key_vault_url: str = field(default_factory=lambda: os.getenv("AZURE_KEY_VAULT_URL", "").strip())
    azure_ml_endpoint_url: str = field(default_factory=lambda: os.getenv("AZURE_ML_ENDPOINT_URL", "").strip())
    azure_ml_api_key: str = field(default_factory=lambda: os.getenv("AZURE_ML_API_KEY", "").strip())
    azure_ml_deployment_name: str = field(
        default_factory=lambda: os.getenv("AZURE_ML_DEPLOYMENT_NAME", "mobilenetv2-crop-disease-v1").strip()
    )
    azure_storage_connection_string: str = field(
        default_factory=lambda: os.getenv("AZURE_STORAGE_CONNECTION_STRING", "").strip()
    )
    azure_blob_container_name: str = field(
        default_factory=lambda: os.getenv("AZURE_BLOB_CONTAINER_NAME", "leaf-images").strip()
    )
    azure_sql_connection_string: str = field(
        default_factory=lambda: os.getenv("AZURE_SQL_CONNECTION_STRING", "").strip()
    )

    confidence_high_threshold: float = field(
        default_factory=lambda: float(os.getenv("CONFIDENCE_HIGH_THRESHOLD", "0.80"))
    )
    confidence_low_threshold: float = field(
        default_factory=lambda: float(os.getenv("CONFIDENCE_LOW_THRESHOLD", "0.60"))
    )
    keyvault_loaded_keys: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        LOCAL_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
        if self.azure_key_vault_url:
            loaded = _try_load_keyvault_secrets(self.azure_key_vault_url)
            if loaded:
                self.keyvault_loaded_keys = list(loaded.keys())
                self.azure_ml_endpoint_url = os.getenv("AZURE_ML_ENDPOINT_URL", self.azure_ml_endpoint_url)
                self.azure_ml_api_key = os.getenv("AZURE_ML_API_KEY", self.azure_ml_api_key)
                self.azure_storage_connection_string = os.getenv(
                    "AZURE_STORAGE_CONNECTION_STRING", self.azure_storage_connection_string
                )
                self.azure_sql_connection_string = os.getenv(
                    "AZURE_SQL_CONNECTION_STRING", self.azure_sql_connection_string
                )

    @property
    def has_azure_ml(self) -> bool:
        return self.app_mode != "local" and bool(self.azure_ml_endpoint_url and self.azure_ml_api_key)

    @property
    def has_azure_blob(self) -> bool:
        return self.app_mode != "local" and bool(self.azure_storage_connection_string)

    @property
    def has_azure_sql(self) -> bool:
        return self.app_mode != "local" and bool(self.azure_sql_connection_string)

    @property
    def has_azure_keyvault(self) -> bool:
        return self.app_mode != "local" and bool(self.azure_key_vault_url)

    def service_status(self) -> dict[str, dict[str, str | bool]]:
        """Return transparent connectivity status for each Azure service and local fallback."""
        return {
            "Azure Machine Learning": {
                "configured": self.has_azure_ml,
                "backend": "Azure ML Managed Online Endpoint" if self.has_azure_ml else "Local Vision Engine (NumPy/PIL Fallback)",
                "detail": self.azure_ml_deployment_name if self.has_azure_ml else "Set AZURE_ML_ENDPOINT_URL & AZURE_ML_API_KEY to enable cloud inference",
            },
            "Azure Blob Storage": {
                "configured": self.has_azure_blob,
                "backend": f"Azure Blob ({self.azure_blob_container_name})" if self.has_azure_blob else "Local Disk Store (data/uploads)",
                "detail": "Cloud object storage active" if self.has_azure_blob else "Set AZURE_STORAGE_CONNECTION_STRING to sync leaf photos to Azure",
            },
            "Azure SQL Database": {
                "configured": self.has_azure_sql,
                "backend": "Azure SQL Server" if self.has_azure_sql else "Local SQLite (data/crop_advisory.db)",
                "detail": "Managed cloud RDBMS active" if self.has_azure_sql else "Set AZURE_SQL_CONNECTION_STRING for Azure SQL persistence",
            },
            "Azure Key Vault": {
                "configured": self.has_azure_keyvault,
                "backend": "Azure Key Vault + Managed Identity" if self.has_azure_keyvault else "Local .env / Environment Variables",
                "detail": f"Loaded {len(self.keyvault_loaded_keys)} secret(s)" if self.keyvault_loaded_keys else "Set AZURE_KEY_VAULT_URL for production secret management",
            },
        }


def get_config() -> AppConfig:
    
    return AppConfig()
