from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="COLIBRI_", env_file=".env", extra="ignore")

    db_path: str = "./data/colibri.sqlite3"
    provider: str = "mock"
    model: str = "mock-model"
    base_url: str = "http://127.0.0.1:8080/v1"
    api_key: str = ""
    request_timeout: float = 45.0
    max_context_chars: int = 12_000


settings = Settings()
