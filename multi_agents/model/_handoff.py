from typing import Literal

from pydantic import BaseModel, Field


class ReplyToUser(BaseModel):
    assistant_message: str = ""


class ManagerHandoff(BaseModel):
    target_agent_name: Literal["booking_agent", "general_agent", "cancel_booking_agent"] = Field(..., description="The name of the agent to hand off to.")


class CancelBookingHandoff(BaseModel):
    target_agent_name: Literal["manager_agent"] = Field(..., description="The name of the agent to hand off to.")


class BookingHandoff(BaseModel):
    target_agent_name: Literal["manager_agent"] = Field(
        ..., description="The name of the agent to hand off to."
    )


class GeneralHandoff(BaseModel):
    target_agent_name: Literal["manager_agent"] = Field(..., description="The name of the agent to hand off to.")
