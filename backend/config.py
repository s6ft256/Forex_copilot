try:
    # newer pydantic splits settings into pydantic-settings
    from pydantic_settings import BaseSettings
except Exception:
    # fallback for older installs
    from pydantic import BaseSettings


class Settings(BaseSettings):
    ALPHA_VANTAGE_KEY: str | None = None
    DATABASE_URL: str = "sqlite+aiosqlite:///./dev.db"  # default for dev
    ENV: str = "development"
    TELEGRAM_BOT_TOKEN: str | None = None
    TELEGRAM_CHAT_ID: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()
