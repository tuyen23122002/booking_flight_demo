import logging
from typing import Any

import openai
from openai.types.chat import ChatCompletionMessage, ChatCompletionMessageParam

from multi_agents import exceptions


class _Settings:
    openai_client: openai.Client


def setup(base_url: str, api_key: str) -> None:
    _Settings.openai_client = openai.Client(base_url=base_url, api_key=api_key)


async def a_create_completion(
    model: str, messages: list[ChatCompletionMessageParam] | list[Any], *, max_token: int = 4096, **kwargs: Any
) -> ChatCompletionMessage | Any:
    response = _Settings.openai_client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_token,
        **kwargs,
    )

    if not response:
        logging.error("LLM: Failed to extract information from the request.")
        raise exceptions.ExternalServiceError("LLM: Failed to extract information from the request.")
    return response.choices[0].message
