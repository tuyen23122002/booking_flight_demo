from typing import Any

from comet import exceptions
from comet.utils import AsyncApiClient, RESTResponse, get_api_client

from ui.schemas.assistant_response import ChatResponse


class _Settings:
    a_client: AsyncApiClient
    api_key: str


def setup(api_host: str, api_key) -> None:
    _Settings.a_client = get_api_client(url=api_host, async_client=True)
    _Settings.api_key = api_key


async def chat(content: str, sender_id: str, metadata: dict[str, Any] | None = None, session_id: str | None = None) -> ChatResponse:
    response: RESTResponse = await _Settings.a_client.call_api(
        resource_path="/api/chat",
        method="POST",
        body={"content": content, "sender_id": sender_id, "metadata": metadata, "session_id": session_id},
        header_params=await _get_headers(),
        max_retries=3,
        _request_timeout=300,
    )

    if response.status != 200:
        raise exceptions.ExternalServiceError("Failed to get chat")

    return ChatResponse(**response.get_data()["data"]["assistant_message"])


async def _get_headers() -> dict[str, str]:
    return {"accept": "application/json", "Content-Type": "application/json", "Authorization": f"Bearer {_Settings.api_key}"}
