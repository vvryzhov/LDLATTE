from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    telegram_bot_token: str = ""
    backend_base_url: str = "http://backend:8000"
    bot_api_token: str = ""


settings = BotSettings()
