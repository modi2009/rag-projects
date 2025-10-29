import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Multimodal RAG"
    ENV: str = "dev"
    DATA_PATH: str = os.getenv("DATA_PATH", "data/")
    INDEX_PATH: str = os.getenv("INDEX_PATH", "index/")

settings = Settings()
