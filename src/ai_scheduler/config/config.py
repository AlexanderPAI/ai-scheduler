from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PostgresDsn,
    SecretStr,
    computed_field,
)
from pydantic_settings import BaseSettings, SettingsConfigDict, YamlConfigSettingsSource


class RouterConfig(BaseModel):
    """Common provider configuration."""

    model_config = ConfigDict(extra="forbid")

    provider_name: str


class OpenRouterConfig(RouterConfig):
    """OpenRouter configuration."""

    provider_name: Literal["openrouter"]
    base_url: str | None = None
    temperature: float | None = None
    max_tokens: int
    stream: bool


class PostgresConfig(BaseModel):
    """PostgreSQL connection settings."""

    host: str = "postgres"
    port: int = Field(default=5432, ge=1, le=65535)
    db: str
    user: str
    password: SecretStr


class EnvConfig(BaseSettings):
    postgres: PostgresConfig | None = None
    database_url: PostgresDsn | None = Field(default=None, repr=False)
    api_key: str = Field(..., description="The api key for the llm provider.")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="_",
        env_nested_max_split=1,
        extra="ignore",
    )

    @computed_field(repr=False)
    @property
    def postgres_url(self) -> PostgresDsn:
        if self.database_url:
            return self.database_url
        if self.postgres is None:
            raise ValueError("Set DATABASE_URL or provide PostgreSQL settings")
        return PostgresDsn.build(
            scheme="postgresql",
            username=self.postgres.user,
            password=self.postgres.password.get_secret_value(),
            host=self.postgres.host,
            port=self.postgres.port,
            path=self.postgres.db,
        )


ProviderConfig = Annotated[
    OpenRouterConfig,
    Field(discriminator="provider_name"),
]


class AppConfig(BaseSettings):
    providers: list[ProviderConfig] = Field(..., description="The list of providers.")

    model_config = SettingsConfigDict(
        yaml_file="src/ai_scheduler/config/config.yaml",
        yaml_file_encoding="utf-8",
    )

    @classmethod
    def settings_customise_sources(cls, settings_cls, **_):
        return (YamlConfigSettingsSource(settings_cls),)


env = EnvConfig()
app = AppConfig()
