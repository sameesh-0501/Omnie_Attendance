from functools import lru_cache
from urllib.parse import quote_plus
from zoneinfo import ZoneInfo

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Omnie Attendance API"
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_cors_origins: str = Field(
        default="http://localhost:3000",
        alias="API_CORS_ORIGINS",
    )
    auth_mode: str = Field(default="basic", alias="AUTH_MODE")
    db_host: str = Field(default="localhost", alias="DB_HOST")
    db_port: int = Field(default=1433, alias="DB_PORT")
    db_user: str = Field(default="sa", alias="DB_USER")
    db_password: str = Field(default="YourStrong!Passw0rd", alias="DB_PASSWORD")
    db_name: str = Field(default="attendance", alias="DB_NAME")
    db_encrypt: bool = Field(default=False, alias="DB_ENCRYPT")
    db_trust_server_certificate: bool = Field(
        default=True,
        alias="DB_TRUST_SERVER_CERTIFICATE",
    )
    db_connection_timeout_ms: int = Field(
        default=15000,
        alias="DB_CONNECTION_TIMEOUT_MS",
    )
    db_request_timeout_ms: int = Field(
        default=30000,
        alias="DB_REQUEST_TIMEOUT_MS",
    )
    api_jwt_secret: str = Field(default="", alias="API_JWT_SECRET")
    api_jwt_access_token_minutes: int = Field(
        default=480,
        alias="API_JWT_ACCESS_TOKEN_MINUTES",
    )
    organization_timezone: str = Field(
        default="Asia/Kolkata",
        alias="ORGANIZATION_TIMEZONE",
    )
    attendance_regularization_days: int = Field(
        default=30,
        alias="ATTENDANCE_REGULARIZATION_DAYS",
    )
    attendance_default_page_size: int = Field(
        default=20,
        alias="ATTENDANCE_DEFAULT_PAGE_SIZE",
    )
    attendance_max_page_size: int = Field(
        default=100,
        alias="ATTENDANCE_MAX_PAGE_SIZE",
    )
    admin_email: str = Field(default="admin@example.com", alias="ADMIN_EMAIL")
    admin_password: str = Field(default="ChangeMe123!", alias="ADMIN_PASSWORD")
    nextauth_secret: str = Field(default="", alias="NEXTAUTH_SECRET")
    azure_tenant_id: str = Field(default="", alias="AZURE_TENANT_ID")
    azure_client_id: str = Field(default="", alias="AZURE_CLIENT_ID")
    azure_swagger_client_id: str = Field(default="", alias="AZURE_SWAGGER_CLIENT_ID")
    azure_authority: str = Field(default="", alias="AZURE_AUTHORITY")
    azure_issuer: str = Field(default="", alias="AZURE_ISSUER")
    azure_audience: str = Field(default="", alias="AZURE_AUDIENCE")
    azure_scope: str = Field(default="access_as_user", alias="AZURE_SCOPE")

    @property
    def azure_swagger_client_id_url(self) -> str:
        if self.azure_swagger_client_id.strip():
            return self.azure_swagger_client_id.strip()

        if self.azure_client_id.strip():
            return self.azure_client_id.strip()

        return ""

    @property
    def azure_authority_url(self) -> str:
        if self.azure_authority.strip():
            authority = self.azure_authority.strip().rstrip("/")
            return authority.removesuffix("/v2.0")

        if self.azure_tenant_id.strip():
            return (
                "https://login.microsoftonline.com/"
                f"{self.azure_tenant_id.strip()}"
            )

        return ""

    @property
    def azure_issuer_url(self) -> str:
        if self.azure_issuer.strip():
            return self.azure_issuer.rstrip("/")

        if self.azure_tenant_id.strip():
            return (
                "https://login.microsoftonline.com/"
                f"{self.azure_tenant_id.strip()}/v2.0"
            )

        return ""

    @property
    def azure_audience_url(self) -> str:
        if self.azure_audience.strip():
            return self.azure_audience.strip()

        if self.azure_client_id.strip():
            return f"api://{self.azure_client_id.strip()}"

        return ""

    @property
    def azure_scope_url(self) -> str:
        if self.azure_audience_url:
            return f"{self.azure_audience_url}/{self.azure_scope.strip()}"

        return self.azure_scope.strip()

    @property
    def azure_authorization_url(self) -> str:
        if not self.azure_authority_url:
            return ""

        return f"{self.azure_authority_url}/oauth2/v2.0/authorize"

    @property
    def azure_token_url(self) -> str:
        if not self.azure_authority_url:
            return ""

        return f"{self.azure_authority_url}/oauth2/v2.0/token"

    @property
    def azure_openid_config_url(self) -> str:
        if not self.azure_authority_url:
            return ""

        return f"{self.azure_authority_url}/v2.0/.well-known/openid-configuration"

    @property
    def database_connection_timeout_seconds(self) -> int:
        return max((self.db_connection_timeout_ms + 999) // 1000, 1)

    @property
    def database_request_timeout_seconds(self) -> int:
        return max((self.db_request_timeout_ms + 999) // 1000, 1)

    @property
    def basic_jwt_secret(self) -> str:
        if self.api_jwt_secret.strip():
            return self.api_jwt_secret.strip()

        if self.nextauth_secret.strip():
            return self.nextauth_secret.strip()

        return "replace-with-a-long-random-secret"

    @property
    def basic_jwt_access_token_seconds(self) -> int:
        return max(self.api_jwt_access_token_minutes * 60, 60)

    @property
    def database_url(self) -> str:
        server = self.db_host.strip()
        if self.db_port:
            server = f"{server},{self.db_port}"

        odbc_connection = ";".join(
            [
                f"DRIVER={{{'ODBC Driver 18 for SQL Server'}}}",
                f"SERVER={server}",
                f"DATABASE={self.db_name.strip()}",
                f"UID={self.db_user}",
                f"PWD={self.db_password}",
                f"Encrypt={'yes' if self.db_encrypt else 'no'}",
                (
                    "TrustServerCertificate="
                    f"{'yes' if self.db_trust_server_certificate else 'no'}"
                ),
                (
                    "Connection Timeout="
                    f"{self.database_connection_timeout_seconds}"
                ),
            ]
        )
        return f"mssql+pyodbc:///?odbc_connect={quote_plus(odbc_connection)}"

    @property
    def cors_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.api_cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def organization_timezone_info(self) -> ZoneInfo:
        return ZoneInfo(self.organization_timezone)

    @property
    def is_microsoft_auth_enabled(self) -> bool:
        return self.auth_mode.strip().lower() == "microsoft"


@lru_cache
def config() -> Config:
    return Config()
