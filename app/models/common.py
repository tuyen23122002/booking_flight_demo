from __future__ import annotations

from comet.dialogue_manager import Request as CometRequest
from pydantic import BaseModel, Field


class Request(CometRequest):
    metadata: UserMetadata | None = Field(
        None,
        description="The context of the user query. The data will be saved in a immediate turn.",
    )


class UserMetadata(BaseModel):
    thread_id: str | None = Field(None, description="The thread id of the user. Use to push logs to literal")
    room_id: str | None = Field(None, description="The room id of the user. Use to push logs to Rocket.Chat")
    message_id: str | None = Field(
        None,
        description="The message id of the user. Use to handler duplicate message.",
    )
    sender_name: str | None = Field(None, description="The sender name of the user.")
