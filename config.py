from pydantic_settings import BaseSettings,SettingsConfigDict
from pydantic import PostgresDsn, Field

class Settings(BaseSettings):
    # Database settings
    
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )
    database_url: str


settings = Settings()                                         

