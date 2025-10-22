from mindmesh.node_agent import NodeAgent

from multi_agents import model

from ._booking_agent import create_booking_agent
from ._cancel_booking_agent import create_cancel_booking_agent
from ._general_agent import create_general_agent
from ._manager_agent import create_manager_agent


class _Settings:
    manager_agent: NodeAgent[model.BookingDeps, model.ManagerHandoff]
    general_agent: NodeAgent[model.BookingDeps, model.ReplyToUser | model.GeneralHandoff]
    booking_agent: NodeAgent[model.BookingDeps, model.ReplyToUser | model.BookingHandoff]
    cancel_booking_agent: NodeAgent[model.BookingDeps, model.ReplyToUser | model.CancelBookingHandoff]


def setup(model_name: str) -> None:
    _Settings.manager_agent = create_manager_agent(model_name)
    _Settings.general_agent = create_general_agent(model_name)
    _Settings.booking_agent = create_booking_agent(model_name)
    _Settings.cancel_booking_agent = create_cancel_booking_agent(model_name)


def get_manager_agent() -> NodeAgent[model.BookingDeps, model.ManagerHandoff]:
    return _Settings.manager_agent


def get_general_agent() -> NodeAgent[model.BookingDeps, model.ReplyToUser | model.GeneralHandoff]:
    return _Settings.general_agent


def get_booking_agent() -> NodeAgent[model.BookingDeps, model.ReplyToUser | model.BookingHandoff]:
    return _Settings.booking_agent


def get_cancel_booking_agent() -> NodeAgent[model.BookingDeps, model.ReplyToUser | model.CancelBookingHandoff]:
    return _Settings.cancel_booking_agent
