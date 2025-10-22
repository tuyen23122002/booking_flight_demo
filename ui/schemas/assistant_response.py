from typing import Any

from comet.entity import ID, Role
from comet.entity.message import Item
from comet.models.nlp import NLUContainer
from pydantic import BaseModel


class ChatResponse(BaseModel):
    session_id: ID
    role: Role
    content: list[Item]
    rating: int | None = None
    note: str | None = None
    metadata: dict[str, Any] | BaseModel = {}
    nlu_container: NLUContainer | None = None
