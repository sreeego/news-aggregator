from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "news"
    jwt_secret: str
    gnews_key: str = ""
    newsapi_key: str = ""
    providers: list[str] = ["gnews", "newsapi"]
    cookie_secure: bool = False


settings = Settings()
