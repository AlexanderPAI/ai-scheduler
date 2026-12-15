from typing import Self
from urllib.parse import quote

from pydantic import Field, PostgresDsn, SecretStr, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DBConfig(BaseSettings):
    """PostgreSQL connection and gRPC server settings."""

    psql_host: str = "postgres"
    psql_port: int = Field(default=5432, ge=1, le=65535)
    psql_db: str | None = None
    psql_username: str | None = None
    psql_password: SecretStr | None = None
    database_url: PostgresDsn | None = Field(default=None, repr=False)

    grpc_host: str = "0.0.0.0"
    grpc_port: int = Field(default=50051, ge=1, le=65535)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        hide_input_in_errors=True,
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_connection(self) -> Self:
        if self.database_url is None and not (
            self.psql_db and self.psql_username and self.psql_password
        ):
            raise ValueError(
                "Set DATABASE_URL or provide PSQL_DB, PSQL_USERNAME and PSQL_PASSWORD"
            )
        return self

    @computed_field(repr=False)
    @property
    def postgres_url(self) -> PostgresDsn:
        if self.database_url is not None:
            _, _, address = str(self.database_url).partition("://")
            return PostgresDsn(f"postgresql+asyncpg://{address}")

        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=quote(self.psql_username, safe=""),
            password=quote(self.psql_password.get_secret_value(), safe=""),
            host=self.psql_host,
            port=self.psql_port,
            path=self.psql_db,
        )


db_config = DBConfig()
