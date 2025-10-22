import logging
from typing import Any

from comet.utils import AsyncApiClient, RESTResponse, get_api_client

from multi_agents import exceptions
from multi_agents.utility.entity_resolver.resolver import sf_process

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

AIRLINE_CODE_DICT = {item["code"]: item["airline"] for item in sf_process.airline_codes}


class _Settings:
    client: AsyncApiClient
    api_key: str
    api_secret: str
    max_retries: int
    timeout_in_secs: int


def setup(api_host: str, api_key: str, api_secret: str) -> None:
    _Settings.client = get_api_client(url=api_host, async_client=True)
    _Settings.api_key = api_key
    _Settings.api_secret = api_secret
    _Settings.timeout_in_secs = 30
    _Settings.max_retries = 3


async def _prepare_input(params: dict[str, Any]) -> dict[str, Any]:
    """
    Convert body request parameters to valid Search API parameters.
    """
    originLocationCode = await sf_process._normalize_airport_code(raw_airport=params.get("departure_from"))
    destinationLocationCode = await sf_process._normalize_airport_code(raw_airport=params.get("arrival_to"))
    departureDate = params.get("departure_date")

    adults = params.get("adults")
    children = params.get("children")

    includedAirlineCodes = await sf_process._normalize_airline_code(raw_airline=params.get("airlines"))
    currencyCode = params.get("currency") or "VND"

    stops = params.get("num_transit") or 0
    nonStop = "true"
    if stops > 0:
        nonStop = "false"

    travelClass = params.get("travel_class") or "ECONOMY"
    travelClass = travelClass.upper()

    return dict(
        originLocationCode=originLocationCode,
        destinationLocationCode=destinationLocationCode,
        departureDate=departureDate,
        adults=adults,
        children=children,
        travelClass=travelClass,
        includedAirlineCodes=includedAirlineCodes,
        currencyCode=currencyCode,
        nonStop=nonStop
    )


def _prepare_output(response: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Returns the necessary information.
    """
    formated_response = []
    if "data" in response:
        for item in response["data"]:
            airline_code = item["itineraries"][0]["segments"][0]["carrierCode"]
            airline_num = item["itineraries"][0]["segments"][0]["number"]
            airline = AIRLINE_CODE_DICT[airline_code]
            flight_number = f"{airline_code} {airline_num}"

            departure = item["itineraries"][0]["segments"][0]["departure"]
            departure_date = departure["at"].split("T")[0].strip()
            departure_time = departure["at"].split("T")[1].strip()
            departure_from = departure["iataCode"]

            arrival_to = item["itineraries"][0]["segments"][0]["arrival"]["iataCode"]

            travel_class = item["travelerPricings"][0]["fareDetailsBySegment"][0]["cabin"]

            price = item["price"]["total"]

            formated_response.append(
                dict(
                    airline=airline,
                    flight_number=flight_number,
                    departure_date=departure_date,
                    departure_time=departure_time,
                    departure_from=departure_from,
                    arrival_to=arrival_to,
                    travel_class=travel_class,
                    original_ticket_price=price
                )
            )
    return formated_response


async def search_flight_api_call(params: dict[str, Any]) -> list[Any]:
    """
    Search for flight information based on the information provided.
    """
    search_params = await _prepare_input(params=params)
    search_params = {key: value for key, value in search_params.items() if value}

    logger.error(f"[AMADEUS] search flight params: {search_params}")

    final_results = []
    try:
        search_res: RESTResponse = await _Settings.client.call_api(
            resource_path="/v2/shopping/flight-offers",
            method="GET",
            query_params=search_params,
            header_params=await __get_headers(),
            _request_timeout=_Settings.timeout_in_secs,
            max_retries=_Settings.max_retries,
        )

        if search_res.status != 200:
            logger.error(f"[AMADEUS] search flight failed: {search_res.reason}")
            raise exceptions.ExternalServiceError(f"Search flight failed: {search_res.reason}")

        response = search_res.get_data()
        final_results = _prepare_output(response=response)

    except Exception as e:
        logger.exception(f"[AMADEUS] error search flight: {e}")

    return final_results


async def __get_headers() -> dict[str, str]:
    access_token = await __get_access_token()
    return {"accept": "application/json", "Content-Type": "application/json", "Authorization": f"Bearer {access_token}"}


async def __get_access_token() -> str:
    result: RESTResponse = await _Settings.client.call_api(
        resource_path="/v1/security/oauth2/token",
        method="POST",
        header_params={"Content-Type": "application/x-www-form-urlencoded"},
        body={
            "grant_type": "client_credentials",
            "client_id": _Settings.api_key,
            "client_secret": _Settings.api_secret,
        },
        _request_timeout=_Settings.timeout_in_secs,
        max_retries=_Settings.max_retries
    )
    access_token = result.get_data().get("access_token")
    return access_token
