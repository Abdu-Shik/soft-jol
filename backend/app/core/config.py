from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Soft Jol API"
    environment: str = "development"
    database_url: str = "postgresql+asyncpg://softjol:softjol@localhost:5432/softjol"


settings = Settings()
