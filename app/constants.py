import dataclasses


@dataclasses.dataclass
class UserIntent:
    other: str = "OTHER"
    qna: str = "QNA"
    clear_context: str = "CLEAR_CONTEXT"
