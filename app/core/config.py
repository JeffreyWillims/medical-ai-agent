from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    """
    Глобальная конфигурация приложения.
    Обеспечивает $O(1)$ доступ к валидированным переменным окружения.
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    PROJECT_NAME: str = "Medical AI Agent"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    OPENAI_API_KEY: SecretStr = SecretStr("sk-placeholder")

    POSTGRES_USER: str = "ai_user"
    POSTGRES_PASSWORD: str = "ai_secure_pass"
    POSTGRES_DB: str = "medical_db"
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432

    @property
    def async_database_url(self) -> str:
        """Сборка DSN для SQLAlchemy 2.0 (asyncpg)."""
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"


settings = Settings()