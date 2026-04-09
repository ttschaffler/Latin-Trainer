from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Expense Tracker AI"
    database_url: str = "sqlite:///./expenses.db"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"

    model_config = {"env_file": ".env"}


settings = Settings()
