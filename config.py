from pydantic import BaseModel
class Settings(BaseModel):
    # Database settings
    database_url: str
    model_config={
        "env_file": ".env",
        "env_file_encoding": "utf-8"
    }

settings = Settings()                                         