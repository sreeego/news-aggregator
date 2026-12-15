from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PLACEHOLDER_JWT_SECRET = "replace-with-32-plus-random-characters"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "news"
    jwt_secret: str
    gnews_key: str = ""
    newsapi_key: str = ""
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    providers: list[str] = ["gnews", "newsapi"]
    cookie_secure: bool = False

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        cleaned = value.strip()
        if cleaned == PLACEHOLDER_JWT_SECRET:
            raise ValueError(
                "JWT_SECRET must be changed from the .env.example placeholder."
            )
        if len(cleaned) < 32:
            raise ValueError("JWT_SECRET must be at least 32 characters long.")
        return cleaned


settings = Settings()
