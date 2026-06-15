from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    github_token: str = ""  # optional — increases rate limit from 60 to 5000 req/hour

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
