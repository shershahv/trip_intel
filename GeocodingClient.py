import json
import os

import requests
from requests.exceptions import HTTPError, Timeout
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("API_KEY")
try:
    response = requests.get(
        "https://api.geoapify.com/v1/geocode/search",
        params={"text": "Washington", "apiKey": api_key},
        timeout=10  # Set a timeout of 10 seconds
    )
    response.raise_for_status()  # Raise an exception for HTTP errors
except HTTPError as http_err:
    print(f"HTTP error occurred: {http_err}")
    exit(1)
except Timeout as timeout_err:
    print(f"Request timed out: {timeout_err}")
    exit(1)
else:
    print("Request successful")


try:
    response_json = response.json()
except json.JSONDecodeError:
    print("Error: Failed to decode JSON response")
    exit(1) 

json_data = response_json['features'][0]
country = json_data['properties']['country']
longtitude = json_data['properties']['lon']
latitude = json_data['properties']['lat']
print(f"Country: {country}, Longitude: {longtitude}, Latitude: {latitude}")
