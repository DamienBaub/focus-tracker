from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings. Values come from .env, then fall back to these defaults."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    user_name: str = "Damien"
    daily_focus_goal_min: int = 120
    daily_sessions_goal: int = 4

    database_url: str = "sqlite:///focus.db"

    llm_base_url: str = "http://127.0.0.1:8080/v1"
    llm_api_key: str = "not-needed"
    llm_model: str = "qwen4"

    git_repos: str = ""  # comma-separated paths to repos you want commits counted from


settings = Settings()
