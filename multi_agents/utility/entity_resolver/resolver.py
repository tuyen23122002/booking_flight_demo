
import json
from pathlib import Path


class SearchFlightProcess:
    def __init__(self):
        self.airline_codes = self._read_search_flight_json(
            path=f"{self.search_flight_dir}/airline_code.json"
        )
        self.airport_codes = self._read_search_flight_json(
            path=f"{self.search_flight_dir}/airport_code.json"
        )

    @property
    def search_flight_dir(self) -> str:
        current_dir = Path(__file__)
        search_flight_dir = current_dir.parent
        return search_flight_dir

    async def _normalize_airline_code(self, raw_airline: str | None, thres_score: float = 0.7) -> str:
        if not raw_airline:
            return None

        if len(raw_airline) in (2, 3) and raw_airline.isupper():
            return raw_airline

        candidates = {}
        for item in self.airline_codes:
            airline_variants = (item["airline"], item["airline"].lower(), item["airline"].upper())
            if any(raw_airline in airline_variant for airline_variant in airline_variants):
                code = item["code"]
                max_score = max([self._jaccard_similarity(raw_airline, variant) for variant in airline_variants])
                candidates.update({code: max_score})

        airline_code = max(
            (code_ for code_ in candidates if candidates[code_] >= thres_score), key=candidates.get, default=""
        )
        return airline_code

    async def _normalize_airport_code(self, raw_airport: str, thres_score: float = 0.5) -> str:
        if len(raw_airport) == 3 and raw_airport.isupper():
            return raw_airport

        candidates = {}
        for item in self.airport_codes:
            city_variants = (item["city"], item["city"].lower(), item["city"].upper())
            if any(raw_airport in city_variant for city_variant in city_variants):
                code = item["code"]
                max_score = max([self._jaccard_similarity(raw_airport, variant) for variant in city_variants])
                candidates.update({code: max_score})

        airport_code = max(
            (code_ for code_ in candidates if candidates[code_] >= thres_score), key=candidates.get, default=""
        )
        return airport_code

    def _jaccard_similarity(self, text_1: str, text_2) -> float:
        s1 = set(text_1)
        s2 = set(text_2)
        return len(s1.intersection(s2)) / len(s1.union(s2))

    def _read_search_flight_json(self, path: str) -> list[dict[str, str]]:
        with open(path) as f:
            return json.load(f)


sf_process = SearchFlightProcess()
