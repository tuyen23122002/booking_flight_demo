import logging
from typing import Any

from comet import entity
from comet.components.nlp import IntentClassifier, IntentCLFOutput

from app.constants import UserIntent
from app.models import Query

_logger = logging.getLogger(__name__)


class RegrexQNAClassifier(IntentClassifier):
    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)

    async def _process(self, query: Query, session: entity.Session, **kwargs: Any) -> IntentCLFOutput:
        if query.text.lower() == "clear":
            return IntentCLFOutput(intent=UserIntent.clear_context)

        return IntentCLFOutput(intent=UserIntent.qna)
