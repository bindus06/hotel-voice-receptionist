from pathlib import Path
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).parents[1] / ".env", extra="ignore")
    gemini_api_key: SecretStr = SecretStr("")
    gemini_live_model: str = "gemini-3.8-live"
    frontend_origin: str = "http://localhost:5173"

settings = Settings()
