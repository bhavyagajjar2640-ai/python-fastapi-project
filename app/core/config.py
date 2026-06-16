from pydantic_settings import BaseSettings, SettingsConfigDict
from app.core import messages


class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    @property
    def database_url(self) -> str:
        return (
            f"{messages.DB_DIALECT_PSQL}://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    SECRET_KEY: str = messages.SECRET_KEY
    ALGORITHM: str = messages.ALGORITHM_HS256
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(env_file=messages.ENV_FILE)


settings = Settings()
