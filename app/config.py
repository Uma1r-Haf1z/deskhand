from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DESKHAND_", env_file=".env", extra="ignore")
    db_path: str = "data/deskhand.db"
    internal_key: str = ""
    portal_key: str = ""
    n8n_url: str = "http://127.0.0.1:15678"
    editor_url: str = "http://localhost:15678"
    ollama_url: str = "http://host.docker.internal:11434"
    ollama_model: str = "llama3.2:3b"
    seed_demo: bool = True
    request_timeout: float = 240
    urgent_hours: float = Field(default=4, gt=0)
    high_hours: float = Field(default=24, gt=0)
    normal_hours: float = Field(default=72, gt=0)

    @property
    def deadline_hours(self):
        return {"urgent": self.urgent_hours, "high": self.high_hours, "normal": self.normal_hours}
