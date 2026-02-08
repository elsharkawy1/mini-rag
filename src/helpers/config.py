from pydantic_settings import BaseSettings, SettingsConfigDict


class settings(BaseSettings):
    APP_NAME: str
    APP_VERSION: str
    GEMINI_API_KEY: str
    FILE_ALLOWDED_EXTENSIONS: list
    FILE_SIZE: int

    model_config = SettingsConfigDict(env_file=".env")
        
def get_settings():
    return settings()