from __future__ import annotations

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class AvailitySettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AVAILITY_")

    client_id: str = ""
    client_secret: SecretStr = SecretStr("")
    base_url: str = "https://api.availity.com"
    timeout: float = 30.0
    max_retries: int = 3
