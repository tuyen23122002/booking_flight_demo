import os
import time

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

from app.external import rocketchat

load_dotenv()
TIME_ZONE = "Asia/Ho_Chi_Minh"
os.environ["TZ"] = TIME_ZONE
time.tzset()


class Settings(BaseSettings):
    # Common
    COMET_LOG_LEVEL: str = "INFO"
    COMET_TRACKER_MONGO_HOST: str = "160.30.129.169"
    COMET_TRACKER_MONGO_PORT: int = 27017
    COMET_TRACKER_MONGO_USER: str
    COMET_TRACKER_MONGO_PASSWORD: str
    COMET_TRACKER_MONGO_DB: str

    # Rocketchat
    COMET_ROCKETCHAT_URL: str
    COMET_ROCKETCHAT_USER: str
    COMET_ROCKETCHAT_PASSWORD: str | None = None

    # LiteLLM
    LITELLM_BASE_URL: str
    LITELLM_API_KEY: str
    LITELLM_MODEL_NAME: str

    # Retriever
    RETRIEVER_SERVICE_API_BASE: str
    RETRIEVER_SERVICE_API_KEY: str
    RETRIEVER_SERVICE_INDEX_NAME: str
    RETRIEVER_SERVICE_EMBED_MODEL: str
    RETRIEVER_SERVICE_TOP_K: int

    # Amadeus
    FLIGHT_SEARCH_URL: str
    FLIGHT_SEARCH_API_KEY: str
    FLIGHT_SEARCH_API_SECRET: str

    # Booking coll
    MONGO_BOOKING_COLL: str

    class Config:
        extra = "ignore"


_settings = Settings(_env_file=".env")


def setup() -> None:
    __setup_rocketchat()
    __multi_agent_setup()


def __setup_rocketchat() -> None:
    # Init rocketchat
    if _settings.COMET_ROCKETCHAT_PASSWORD and _settings.COMET_ROCKETCHAT_USER and _settings.COMET_ROCKETCHAT_URL:
        rocketchat.setup(
            url=_settings.COMET_ROCKETCHAT_URL,
            user=_settings.COMET_ROCKETCHAT_USER,
            password=_settings.COMET_ROCKETCHAT_PASSWORD,
        )


def __multi_agent_setup() -> None:
    from multi_agents import setup as multi_agents_setup

    multi_agents_setup()
