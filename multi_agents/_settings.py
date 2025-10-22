from typing import cast

import mindmesh
from dotenv import load_dotenv

from multi_agents import nodes
from multi_agents.config import AppConfig

load_dotenv()


def setup() -> None:
    config = __mindmesh_setup()

    __nodes_setup(config)

    __external_setup(config)

    __graph_setup()


def __mindmesh_setup() -> AppConfig:
    mindmesh.setup(AppConfig, config_path="multi_agents/config/config.yaml")
    return cast(AppConfig, mindmesh.get_config(AppConfig))


def __nodes_setup(config: AppConfig) -> None:
    nodes.setup(model_name=config.llm_settings.model_name)


def __external_setup(config: AppConfig) -> None:
    from multi_agents.external._amadeus import setup as amadeus_setup
    from multi_agents.external.book_ticket import setup as booking_setup
    from multi_agents.external.openai_generator import setup as openai_setup
    from multi_agents.external.retriever import setup as retriever_setup

    openai_setup(
        base_url=config.llm_settings.base_url,
        api_key=config.llm_settings.api_key,
    )

    retriever_setup(
        api_host=config.retriever_settings.api_host,
        client_secret=config.retriever_settings.client_secret,
        index_name=config.retriever_settings.index_name,
        embed_model=config.retriever_settings.embed_model,
        top_k=config.retriever_settings.top_k,
    )

    amadeus_setup(
        api_host=config.amadeus_settings.api_host,
        api_key=config.amadeus_settings.api_key,
        api_secret=config.amadeus_settings.api_secret
    )

    booking_setup(
        host=config.booking_settings.host,
        port=config.booking_settings.port,
        username=config.booking_settings.username,
        password=config.booking_settings.password,
        db_name=config.booking_settings.db_name,
        collection=config.booking_settings.collection,
    )


def __graph_setup() -> None:
    from multi_agents.flows import setup as flows_setup

    flows_setup()
