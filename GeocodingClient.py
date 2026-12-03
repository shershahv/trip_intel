import json
from dataclasses import dataclass

import requests
from requests.exceptions import ConnectionError, HTTPError, Timeout


class GeocodingServiceError(Exception):
    pass


@dataclass
class Destination:
    place_id: str
    name: str
    country: str
    state: str | None
    longitude: float
    latitude: float
    result_type: str
    formatted: str


class GeocodingClient:
    """This class handle API requests to GeoApify's API"""

    def __init__(self, api_key, api_timeout=10):
        self.api_key = api_key
        self.api_url = "https://api.geoapify.com/v1/geocode/search"
        self.api_timeout = api_timeout

    #  Search Location
    def search(self, location):
        try:
            response = requests.get(
                self.api_url,
                params={"text": location, "apiKey": self.api_key},
                timeout=self.api_timeout,
            )
            response.raise_for_status()  # Raise an exception for HTTP errors
        except HTTPError as http_err:
            print(f"HTTP error occurred: {http_err}")
            raise GeocodingServiceError(
                "Geo Location service HTTP Error"
            ) from http_err
        except Timeout as timeout_err:
            print(f"Request timed out: {timeout_err}")
            raise GeocodingServiceError(
                "Geo location service timeout Error"
            ) from timeout_err
        except ConnectionError as conn_err:
            print(f"Connection Error: {conn_err}")
            raise GeocodingServiceError(
                "Could Not Connect to the Geo location service "
            ) from conn_err

        try:
            response_json = response.json()
            return self.parse_results(response_json)

        except json.JSONDecodeError:
            print("Error: Failed to decode JSON response")
            raise


    # Parse Results
    def parse_results(self, response_json) -> list[Destination]:
        location_results = []
        features = response_json.get("features", [])
        if features:
            for location in features:
                properties = location.get("properties")
                place_id = properties.get("place_id")
                name = properties.get("name")
                country = properties.get("country")
                state = properties.get("state")
                longitude = properties.get("lon")
                latitude = properties.get("lat")
                result_type = properties.get("result_type")
                formatted = properties.get("formatted")
                location_results.append(
                    Destination(
                        place_id=place_id,
                        name=name,
                        country=country,
                        state=state,
                        longitude=longitude,
                        latitude=latitude,
                        result_type=result_type,
                        formatted=formatted,
                    )
                )
        return location_results
