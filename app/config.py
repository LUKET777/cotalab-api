from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    brapi_token: str | None = None

    jwt_segredo: str
    jwt_horas: int = 8
    cors_origens: str = "http://localhost:5173"

    demo_senha: str | None = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
