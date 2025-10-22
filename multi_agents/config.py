from __future__ import annotations

from mindmesh import AppConfig as MindmeshAppConfig
from pydantic import BaseModel


class LLMSettings(BaseModel):
    base_url: str
    api_key: str
    model_name: str


class RetrieverSettings(BaseModel):
    api_host: str
    client_secret: str
    index_name: str
    embed_model: str
    top_k: int


class AmadeusSettings(BaseModel):
    api_host: str
    api_key: str
    api_secret: str


class BookingSettings(BaseModel):
    host: str
    port: int
    username: str
    password: str
    db_name: str
    collection: str


class AppConfig(MindmeshAppConfig):
    llm_settings: LLMSettings
    retriever_settings: RetrieverSettings
    amadeus_settings: AmadeusSettings
    booking_settings: BookingSettings
