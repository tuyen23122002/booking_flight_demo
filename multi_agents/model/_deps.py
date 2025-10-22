from typing import Any, Literal

from mindmesh.entity import BaseDeps


class BookingDeps(BaseDeps):
    airline: str | None = None
    flight_number: str | None = None
    departure_from: str | None = None
    arrival_to: str | None = None
    departure_date: str | None = None
    departure_time: str | None = None
    travel_class: Literal["ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"] | None = None
    passenger: list[Any] | None = None
    ancillary: list[Any] | None = None
    original_ticket_price: str | None = None

    def clear(self) -> None:
        self.airline = None
        self.flight_number = None
        self.departure_from = None
        self.arrival_to = None
        self.departure_date = None
        self.departure_time = None
        self.travel_class = None
        self.passenger = None
        self.ancillary = None
        self.original_ticket_price = None


