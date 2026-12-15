from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field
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


class EnvConfig(BaseSettings):
    api_key: str = Field(..., description="The api key for the llm provider.")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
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
