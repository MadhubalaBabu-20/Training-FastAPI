from pydantic_settings import BaseSettings
import secrets


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str = secrets.token_hex(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = {
        "env_file": ".env"
    }

settings = Settings()
