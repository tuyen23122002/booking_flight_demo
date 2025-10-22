import logging
from typing import Any, Literal

from mindmesh.node_agent import NodeAgent, RunContext
from pydantic import BaseModel, Field

from multi_agents import model
from multi_agents.external._amadeus import search_flight_api_call
from multi_agents.external.ancillary import search_first_class, search_insurance_info, search_luggage_info, search_meal_info
from multi_agents.external.book_ticket import cancel_ticket, save_ticket
from multi_agents.external.retriever import insert_docs_into_db, knowledge_retrieval, web_retrieval
from multi_agents.utility.error_handler import a_service_error_handler

logging.basicConfig(level=logging.INFO)
_Logger = logging.getLogger(__name__)


class SearchFlightRequest(BaseModel):
    departure_from: str = Field(
        ...,
        description=(
            "Tên thành phố khởi hành, "
            "phải là tên chuẩn quốc tế, ví dụ: Hanoi, Ho Chi Minh City, Bangkok, New York City... "
            "hoặc là mã IATA của sân bay muốn khởi hành."
        )
    )
    arrival_to: str = Field(
        ...,
        description=(
            "Tên thành phố đến, "
            "phải là tên chuẩn quốc tế, ví dụ: Hanoi, Ho Chi Minh City, Bangkok, New York City... "
            "hoặc là mã IATA của sân bay muốn hạ cánh."
        )
    )
    departure_date: str = Field(..., description="Ngày khởi hành, phải tuân theo định dạng ISO 8601: YYYY-MM-DD")
    adults: int = Field(..., description="Số lượng người lớn")
    children: int = Field(default=0, description="Số lượng trẻ nhỏ")
    airlines: str | None = Field(
        default=None,
        description=(
            "Tên hãng hàng không, "
            "phải là tên chuẩn quốc tế  hoặc mã IATA của hãng"
        )
    )
    currency: str = Field(default="VND", description="Loại tiền tệ")
    num_transit: int | None = Field(
        default=0,
        description="Tìm kiếm các chuyến bay không có điểm dừng ở giữa quãng đường bay hay không"
    )
    travel_class: Literal["ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"] = Field(
        default="ECONOMY", description="Các loại hạng vé"
    )


class AncillaryInfo(BaseModel):
    ancillary_name: str = Field(..., description="Tên dịch vụ bô sung")
    description: str = Field(..., description="Mô tả dịch vụ")
    price: float | str = Field(..., description="Giá của dịch vụ")
    quantity: int | str = Field(..., description="Số lượng")


class PassengerInfo(BaseModel):
    fullname: str = Field(..., description="Họ và tên đầy đủ")
    gender: str | None = Field(default=None, description="Giới tính")
    birthday: str = Field(..., description="Ngày tháng năm sinh (YYYY-MM-DD)")
    phone_number: str = Field(..., description="Số điện thoại")
    emai: str | None = Field(default=None, description="Địa chỉ email")


def add_search_flights_tool(agent: NodeAgent[model.BookingDeps, Any]) -> None:
    @agent.tool
    @a_service_error_handler
    async def search_flights(
        _ctx: RunContext[model.BookingDeps],
        search_request: SearchFlightRequest,
    ) -> dict[str, Any]:
        """
        Find the right flight.
        """
        params = search_request.model_dump()
        search_results = await search_flight_api_call(params=params)

        if not search_results:
            return {
                "message": "Không tìm thấy chuyến bay phù hợp.",
                "data": []
            }
        return {"message": search_results}


def add_get_ancillary_tool(agent: NodeAgent[model.BookingDeps, Any]) -> None:
    @agent.tool
    @a_service_error_handler
    async def get_ancillary(
        _ctx: RunContext[model.BookingDeps],
        travel_class: Literal["ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"],
    ) -> str:
        """
        Find the right flight.
        """
        ancillary_info = ""
        if travel_class in ("BUSINESS", "FIRST"):
            ancillary_info += f"{search_first_class()}\n\n"
        ancillary_info += f"{search_insurance_info()}\n\n" + f"{search_meal_info()}\n\n" + f"{search_luggage_info()}"
        return {"message": ancillary_info}


def add_get_payment_link_tool(agent: NodeAgent[model.BookingDeps, Any]) -> None:
    @agent.tool
    @a_service_error_handler
    async def get_payment_link(_ctx: RunContext[model.BookingDeps]) -> str:
        return {"message": "Link thanh toán: https://ftech.ai/"}


def add_book_ticket_tool(agent: NodeAgent[model.BookingDeps, Any]) -> None:
    @agent.tool
    @a_service_error_handler
    async def book_ticket(
        _ctx: RunContext[model.BookingDeps],
        airline: str,
        flight_number: str,
        departure_from: str,
        arrival_to: str,
        departure_date: str,
        departure_time: str,
        travel_class: Literal["ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"],
        passenger: list[PassengerInfo],
        ancillary: list[AncillaryInfo | None],
        original_ticket_price: str,
    ):
        """
        Books a flight ticket with the specified details.

        Args:
            airline: The name of the airline for the booking.
            departure_from: The departure location (e.g., city or airport code).
            arrival_to: The arrival location (e.g., city or airport code).
            departure_date: The desired departure date for the flight (e.g., 'YYYY-MM-DD').
            travel_class: The class of travel. Must be one of 'ECONOMY',
                          'PREMIUM_ECONOMY', 'BUSINESS', or 'FIRST'.
        """
        passenger = [item.model_dump() for item in passenger]
        ancillary = [item.model_dump() for item in ancillary]
        reserve_code = await save_ticket(
            airline=airline,
            flight_number=flight_number,
            departure_from=departure_from,
            arrival_to=arrival_to,
            departure_date=departure_date,
            departure_time=departure_time,
            travel_class=travel_class,
            passenger=passenger,
            ancillary=ancillary,
            original_ticket_price=original_ticket_price
        )
        if not reserve_code:
            return {"message": "Đặt vé không thành công"}
        return {
            "message": "Đặt vé thành công",
            "reserve_code": f"Mã đặt chỗ là {reserve_code}"
        }


def add_validate_auth_otp_tool(agent: NodeAgent[model.BookingDeps, Any]) -> None:
    @agent.tool
    @a_service_error_handler
    async def validate_auth_otp(_ctx: RunContext[model.BookingDeps], phone_number: str, reserve_code: str, otp_code: str) -> None:
        """
        OTP Authentication.
        """
        return {"message": "Xác thực OTP thành công."}


def add_cancel_booking_tool(agent: NodeAgent[model.BookingDeps, Any]) -> None:
    @agent.tool
    @a_service_error_handler
    async def cancel_booking(_ctx: RunContext[model.BookingDeps], reserve_code: str) -> None:
        """
        Cancels a flight booking using its reserve code.

        This asynchronous function attempts to cancel a booking by calling a backend
        processor with the provided reserve code. It returns a status message
        indicating the outcome of the cancellation attempt.
        """
        cancel_status = await cancel_ticket(reserve_code=reserve_code)
        if cancel_status != 200:
            return {"message": f"Hủy vé có mã đặt chỗ {reserve_code} không thành công."}
        return {"message": f"Hủy vé có mã đặt chỗ {reserve_code} thành công."}


def add_general_retrieval_tool(agent: NodeAgent[model.BookingDeps, Any]) -> None:
    @agent.tool
    @a_service_error_handler
    async def general_retrieval(
        _ctx: RunContext[model.BookingDeps],
        query: str,
    ) -> dict[str, Any]:
        knowledge_thres_score = 0.75
        web_thres_score = 0.6

        documents = await knowledge_retrieval(query=query, thres_score=knowledge_thres_score)
        if not documents:
            documents = await web_retrieval(query=query, thres_score=web_thres_score)
            if documents:
                await insert_docs_into_db(documents=documents, query=query)

        return {"message": documents}
