import json
import os
import sys

import requests
from dotenv import load_dotenv
from requests.exceptions import HTTPError, Timeout

load_dotenv()

geoapify_api_key = os.getenv("GEOAPIFY_API_KEY")
try:
    response = requests.get(
        "https://api.geoapify.com/v1/geocode/search",
        params={"text": "Springfield", "apiKey": geoapify_api_key},
        timeout=10,  # Set a timeout of 10 seconds
    )
    response.raise_for_status()  # Raise an exception for HTTP errors
except HTTPError as http_err:
    print(f"HTTP error occurred: {http_err}")
    sys.exit(1)
except Timeout as timeout_err:
    print(f"Request timed out: {timeout_err}")
    sys.exit(1)
else:
    print("Request successful")


try:
    response_json = response.json()
    print(
        "Response JSON:", response_json.get("features")
    )  # Print the entire JSON response for debugging
except json.JSONDecodeError:
    print("Error: Failed to decode JSON response")
    sys.exit(1)


if response_json.get("features") is not None and len(response_json["features"]) != 0:
    for location in response_json["features"]:
        name = location["properties"]["name"]
        country = location["properties"]["country"]
        longitude = location["properties"]["lon"]
        latitude = location["properties"]["lat"]
        print(
            f"Name: {name}, Country: {country}, Longitude: {longitude}, Latitude: {latitude}"
        )
else:
    print("Error: No destination found in the response")
