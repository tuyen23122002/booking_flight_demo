from __future__ import annotations

from pydantic import BaseModel


class RocketChatRequest(BaseModel):
    channel_id: str
    message_id: str
    timestamp: str
    user_name: str
    user_id: str
    text: str
