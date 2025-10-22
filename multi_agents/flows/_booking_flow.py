from __future__ import annotations

import json
import logging
import traceback
from dataclasses import dataclass
from typing import Any, cast

from devtools import debug
from mindmesh.entity import ID
from mindmesh.graph_agent import BaseNode, End, GraphAgent, GraphRunContext

from multi_agents import model, nodes
from multi_agents.constants import AGENT2NODE, SupportedAgent

_Logger = logging.getLogger(__name__)


def setup() -> None:
    graph_agent = _get_graph_session()
    graph_agent.indexing()


@dataclass
class Manager(BaseNode[model.BookingState, model.BookingDeps]):
    user_prompt: str | None = None

    async def run(self, ctx: GraphRunContext[model.BookingState, model.BookingDeps]) -> General | Booking | CancelBooking | End:
        assert self.user_prompt is not None
        # With Manager node, we need to fetch the message history from both Manager and General nodes
        message_history = await self.fetch_history_messages(session_id=ctx.state.session_id, topics=[self.__class__.__name__, General.__name__])
        ctx.state.message_history = message_history

        result = await nodes.get_manager_agent().run(
            self.user_prompt,
            message_history=message_history,
            deps=ctx.deps,
        )
        await self.publish_message(ctx.state.session_id, result.new_messages())
        ctx.state.new_messages = result.new_messages()

        if AGENT2NODE[result.data.target_agent_name] == ctx.state.previous_node_name:
            return General(self.user_prompt)
        if result.data.target_agent_name == SupportedAgent.general_agent:
            return General(self.user_prompt)
        if result.data.target_agent_name == SupportedAgent.booking_agent:
            return Booking(self.user_prompt)
        if result.data.target_agent_name == SupportedAgent.cancel_booking_agent:
            return CancelBooking(self.user_prompt)

        raise ValueError(f"Unknown result type: {result.data}")


@dataclass
class Booking(BaseNode[model.BookingState, model.BookingDeps]):
    user_prompt: str | None = None

    async def run(self, ctx: GraphRunContext[model.BookingState, model.BookingDeps]) -> Manager | General | End:
        assert self.user_prompt is not None
        message_history = await self.fetch_history_messages(session_id=ctx.state.session_id)
        ctx.state.message_history = message_history

        result = await nodes.get_booking_agent().run(
            self.user_prompt,
            message_history=message_history,
            deps=ctx.deps,
        )
        await self.publish_message(session_id=ctx.state.session_id, messages=result.new_messages())
        ctx.state.new_messages = result.new_messages()

        if isinstance(result.data, model.BookingHandoff):
            if AGENT2NODE[result.data.target_agent_name] == ctx.state.previous_node_name:
                return General(self.user_prompt)
            if result.data.target_agent_name == SupportedAgent.manager_agent:
                return Manager(self.user_prompt)
        elif isinstance(result.data, model.ReplyToUser):
            return End(result.data.assistant_message)

        raise ValueError(f"Unknown result type: {result.data}")


@dataclass
class CancelBooking(BaseNode[model.BookingState, model.BookingDeps]):
    user_prompt: str | None = None

    async def run(self, ctx: GraphRunContext[model.BookingState, model.BookingDeps]) -> Manager | General | End:
        assert self.user_prompt is not None
        message_history = await self.fetch_history_messages(session_id=ctx.state.session_id)
        ctx.state.message_history = message_history

        result = await nodes.get_cancel_booking_agent().run(
            self.user_prompt,
            message_history=message_history,
            deps=ctx.deps,
        )
        await self.publish_message(ctx.state.session_id, result.new_messages())
        ctx.state.new_messages = result.new_messages()

        if isinstance(result.data, model.CancelBookingHandoff):
            if AGENT2NODE[result.data.target_agent_name] == ctx.state.previous_node_name:
                return General(self.user_prompt)
            if result.data.target_agent_name == SupportedAgent.manager_agent:
                return Manager(self.user_prompt)
        elif isinstance(result.data, model.ReplyToUser):
            return End(result.data.assistant_message)

        raise ValueError(f"Unknown result type: {result.data}")


@dataclass
class General(BaseNode[model.BookingState, model.BookingDeps]):
    user_prompt: str | None = None

    async def run(self, ctx: GraphRunContext[model.BookingState, model.BookingDeps]) -> End:
        assert self.user_prompt is not None
        message_history = await self.fetch_history_messages(session_id=ctx.state.session_id)
        ctx.state.message_history = message_history

        result = await nodes.get_general_agent().run(
            self.user_prompt,
            message_history=message_history,
            deps=ctx.deps,
        )
        await self.publish_message(ctx.state.session_id, result.new_messages())
        ctx.state.new_messages = result.new_messages()

        return End(result.data)


@dataclass
class UserProxy(BaseNode[model.BookingState, model.BookingDeps]):
    user_prompt: str | None = None

    async def run(self, ctx: GraphRunContext[model.BookingState, model.BookingDeps]) ->  Manager | General | Booking | CancelBooking:
        assert self.user_prompt is not None
        assert ctx.state.previous_node_name is not None

        ctx.state.message_history = None
        ctx.state.new_messages = None

        node_cls: type[BaseNode[model.BookingState, model.BookingDeps, str]] = {
            Manager.__name__: Manager,
            General.__name__: Manager,
            Booking.__name__: Booking,
            CancelBooking.__name__: CancelBooking,
        }[ctx.state.previous_node_name]

        return node_cls(self.user_prompt)


async def chat_normal(session_id: str, user_query: str) -> tuple[str, list[dict[str, Any]]]:
    session_id = ID(session_id)
    booking_normal_graph = _get_graph_session()
    _Logger.info(f"chat_normal: {session_id} - {user_query}")
    async with booking_normal_graph.acquire_session_lock(session_id) as graph:
        try:
            graph = cast(GraphAgent[model.BookingState, model.BookingDeps, str], graph)

            # Choose initial node based on state
            start_node = UserProxy(user_prompt=user_query) if graph.state.previous_node_name else Manager(user_prompt=user_query)

            run_result = await graph.run(start_node, state=graph.state, deps=graph.deps)
            debug([e.data_snapshot() for e in run_result.history])

            return run_result.output, json.loads(graph.dump_history(run_result.history))
        except Exception as e:
            traceback.print_exception(type(e), e, e.__traceback__)

            # Add logging for sentry capture
            _Logger.error(f"Error: {e}")
            graph.state.previous_node_name = None
            msg_error = "Xin lỗi có lỗi xảy ra, rất tiếc vì sự bất tiện này. Đội ngũ chúng tôi sẽ xem xét và khắc phục sớm nhất."
            return msg_error, []


def _get_graph_session() -> GraphAgent[model.BookingState, model.BookingDeps, str]:
    booking_normal_graph = GraphAgent[model.BookingState, model.BookingDeps, str](
        nodes=(Manager, General, Booking, CancelBooking, UserProxy),
        name="booking_normal_graph",
        state_type=model.BookingState,
        deps_type=model.BookingDeps,
        run_end_type=str,
        max_loop_iterations=10,
    )
    return booking_normal_graph
