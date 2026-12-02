import requests
from requests.exceptions import HTTPError, Timeout, ConnectionError, JSONDecodeError

from dataclasses import dataclass


class PlacesClientError(Exception):
    pass


class PlacesClient:
    def __init__(self, api_key, timeout=10):
        self.base_url = "https://api.opentripmap.com/0.1/en/places/radius"
        self.api_key = api_key
        self.timeout = timeout

    def search_nearby(self, latitude, longitude):
        try:
            response = requests.get(
                url=self.base_url,
                params={
                    "radius": 10000,
                    "lon": longitude,
                    "lat": latitude,
                    "rate": 2,
                    "limit": 20,
                    "apikey": self.api_key,
                },
                timeout=self.timeout,
            )

            response.raise_for_status()

        except HTTPError as http_err:
            print(f"HTTP error occurred: {http_err}")
            raise PlacesClientError("Places service HTTP Error") from http_err
        except Timeout as timeout_err:
            print(f"Request timed out: {timeout_err}")
            raise PlacesClientError("Places service timeout Error") from timeout_err
        except ConnectionError as conn_err:
            print(f"Connection Error: {conn_err}")
            raise PlacesClientError(
                "Could Not Connect to the Places service "
            ) from conn_err

        try:
            response_json = response.json()
            return self.parse_location(response_json)

        except JSONDecodeError as e:
            raise PlacesClientError("Error: Failed to decode JSON response") from e

    def parse_location(self, response_json):
        features = response_json.get("features", [])
        places = []
        for feature in features:
            properties = feature.get("properties", {})
            geometry = feature.get("geometry")
            xid = properties["xid"]
            name = properties["name"]
            distance = properties["dist"]
            rating = properties["rate"]
            kinds = properties["kinds"].split(',')
            latitude = geometry["coordinates"][1]
            longitude = geometry["coordinates"][0]
            places.append(
                Place(
                    xid=xid,
                    name=name,
                    longitude=longitude,
                    latitude=latitude,
                    distance=distance,
                    rating=rating,
                    kinds=kinds,
                )
            )
        return places


@dataclass
class Place:
    xid: str
    name: str
    longitude: float
    latitude: float
    distance: float
    rating: int
    kinds: list[str]



