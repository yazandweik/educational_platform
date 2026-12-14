from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    # Database settings
    database_url: str
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

settings = Settings()                                         

print(settings.database_url)  # Outputs the secret link stored inside your .env file