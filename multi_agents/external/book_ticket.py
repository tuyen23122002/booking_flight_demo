import datetime
import json
import logging
import random
import string
from typing import Any

import pytz
from bson import json_util
from pymongo import MongoClient

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

EXISTED_RESERVE_CODE = set()


class _Settings:
    client: MongoClient
    username: str
    index_name: str
    password: str
    db_name: str
    collection: str
    timeout_in_secs: int
    max_retries: int


def setup(host: str, port: str, username: str, password: str, db_name: str, collection: str) -> None:
    _Settings.client = MongoClient(host=host, port=port, username=username, password=password)
    _Settings.db_name = db_name
    _Settings.collection = collection
    _Settings.timeout_in_secs = 30
    _Settings.max_retries = 2


def _dump_bson_to_json(data: Any) -> Any:
    return json.loads(json_util.dumps(data))


def _get_time_vn_now() -> str:
    utc_time = datetime.datetime.now(pytz.utc)
    vietnam_tz = pytz.timezone("Asia/Ho_Chi_Minh")
    vietnam_time = utc_time.astimezone(vietnam_tz).isoformat()
    return vietnam_time


def _get_collection() -> Any:
    return _Settings.client[_Settings.db_name][_Settings.collection]


def _generate_reserve_code(length: int = 6) -> str:
    """
    Generates a unique alphanumeric reserve code of a specified length.

    The code contains at least one letter and one digit and is checked against
    a set of existing reserve codes to ensure uniqueness.

    Args:
        length: The desired length of the reserve code. Defaults to 6.

    Returns:
        A unique alphanumeric reserve code.
    """
    chars = string.ascii_uppercase + string.digits
    while True:
        reserve_code = "".join(random.choice(chars) for _ in range(length))
        if (any(c.isalpha() for c in reserve_code) and any(c.isdigit() for c in reserve_code) and reserve_code not in EXISTED_RESERVE_CODE):
            EXISTED_RESERVE_CODE.add(reserve_code)
            return reserve_code


async def save_ticket(
    airline: str,
    flight_number: str,
    departure_from: str,
    arrival_to: str,
    departure_date: str,
    departure_time: str,
    travel_class: str,
    passenger: list[dict[str, Any]],
    ancillary: list[dict[str, Any]],
    original_ticket_price: str,
) -> str:
    """
    Saves a new ticket document to the collection.

    Generates a unique reserve code, constructs the ticket document, and attempts
    to insert it into the MongoDB collection.

    Args:
        airline: The name of the airline.
        departure_from: The departure location.
        arrival_to: The arrival location.
        departure_date: The date of departure.
        travel_class: The travel class.
        passenger: A list of dictionaries, each representing a passenger.
        ancillary: A list of dictionaries, each representing an ancillary service.

    Returns:
        The generated reserve code if the ticket is saved successfully, otherwise an empty string.
    """
    reserve_code = _generate_reserve_code()
    document = dict(
        reserve_code=reserve_code,
        airline=airline,
        flight_number=flight_number,
        departure_from=departure_from,
        arrival_to=arrival_to,
        departure_date=departure_date,
        departure_time=departure_time,
        travel_class=travel_class,
        passenger=passenger,
        ancillary=ancillary,
        original_ticket_price=original_ticket_price,
        status="BOOKED",
        booking_time=_get_time_vn_now()
    )
    collection = _get_collection()
    try:
        insert_res = collection.insert_one(document)
        logger.info(f"[MONGO-DB] insert successfully, record ID: {str(insert_res.inserted_id)}")
        return reserve_code

    except Exception as e:
        logger.error(f"[MONGO-DB] insert failed: {e}")
        return ""


async def get_ticket(reserve_code: str) -> dict[str, Any]:
    """
    Retrieves a ticket document based on its reserve code.

    Args:
        reserve_code: The unique reserve code of the ticket.

    Returns:
        A dictionary representing the ticket document if found, with BSON types
        converted to JSON-compatible types, otherwise an empty dictionary.
    """
    query = {"reserve_code": reserve_code}
    collection = _get_collection()
    results = collection.find_one(query)
    results = _dump_bson_to_json(results)
    if not results:
        return {}
    return results


async def cancel_ticket(reserve_code: str) -> int:
    """
    Cancels a ticket by updating its status to "CANDEL".

    Retrieves the ticket by its reserve code and updates the 'status' field
    in the database.

    Args:
        reserve_code: The unique reserve code of the ticket to cancel.

    Returns:
        200 if the ticket is found and the status is updated successfully,
        404 if the ticket is not found.
    """
    query = {"reserve_code": reserve_code}
    document = await get_ticket(reserve_code=reserve_code)

    if document:
        update_fields = {
            "status": "CANDEL",
            "booking_time": _get_time_vn_now()
        }
        collection = _get_collection()
        collection.update_one(query, {"$set": update_fields})
        logger.info("[MONGO-DB] cancel ticket successfully.")
        return 200
    return 404

