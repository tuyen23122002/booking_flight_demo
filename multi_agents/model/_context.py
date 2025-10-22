
from mindmesh.entity import BaseMachineState
from pydantic_ai.messages import ModelMessage

# class GroupContext(Context):
#     steps: list[dict[str, Any]]
#     deps_metadata: dict[str, Any] | None = None


class BookingState(BaseMachineState):
    message_history: list[ModelMessage] | None = None
    new_messages: list[ModelMessage] | None = None
    # previous_node_name: str | None = None
