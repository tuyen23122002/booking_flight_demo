from dataclasses import dataclass

MOCK_TOOL = False
USE_QNA_LLM = False


@dataclass
class SupportedAgent:
    manager_agent: str = "manager_agent"
    booking_agent: str = "booking_agent"
    flight_search_agent: str = "flight_search_agent"
    general_agent: str = "general_agent"
    cancel_booking_agent: str = "cancel_booking_agent"


@dataclass
class TopicName:
    manager: str = "manager"
    booking: str = "booking"
    flight_search: str = "flight_search"
    general: str = "general"
    cancel_booking: str = "cancel_booking"


AGENT2TOPIC = {
    SupportedAgent.manager_agent: TopicName.manager,
    SupportedAgent.booking_agent: TopicName.booking,
    SupportedAgent.flight_search_agent: TopicName.flight_search,
    SupportedAgent.general_agent: TopicName.general,
    SupportedAgent.cancel_booking_agent: TopicName.cancel_booking

}

AGENT2NODE = {
    SupportedAgent.manager_agent: "Manager",
    SupportedAgent.booking_agent: "Booking",
    SupportedAgent.flight_search_agent: "FlightSearch",
    SupportedAgent.general_agent: "General",
    SupportedAgent.cancel_booking_agent: "CancelBooking"
}
