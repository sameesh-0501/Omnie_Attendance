from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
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
    database_url: str = Field(
        default=(
            "mssql+pyodbc://sa:YourStrong!Passw0rd@localhost:1433/"
            "attendance?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
        ),
        alias="DATABASE_URL",
    )
    admin_email: str = Field(default="admin@omnieattendance.local", alias="ADMIN_EMAIL")
    admin_password: str = Field(default="ChangeMe123!", alias="ADMIN_PASSWORD")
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
    def cors_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.api_cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def is_microsoft_auth_enabled(self) -> bool:
        return self.auth_mode.strip().lower() == "microsoft"


@lru_cache
def get_settings() -> Settings:
    return Settings()
