from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Omnie Attendance API"
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_cors_origins: str = Field(default="http://localhost:3000", alias="API_CORS_ORIGINS")
    database_url: str = Field(
        default="mssql+pyodbc://sa:YourStrong!Passw0rd@localhost:1433/attendance?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes",
        alias="DATABASE_URL"
    )
    admin_email: str = Field(default="admin@omnieattendance.local", alias="ADMIN_EMAIL")
    admin_password: str = Field(default="ChangeMe123!", alias="ADMIN_PASSWORD")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.api_cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
