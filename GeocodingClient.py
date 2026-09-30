import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEOAPIFY_API_KEY")
try:
    response = requests.get(
        "https://api.geoapify.com/v1/geocode/search",
        params={"text": "Washington", "apiKey": api_key},
        timeout=10  # Set a timeout of 10 seconds
    )

except Exception as e:
    print(f"An error occurred: {e}")
    exit(1)


response_json = response.json()
json_data = response_json['features'][0]
country = json_data['properties']['country']
longtitude = json_data['properties']['lon']
latitude = json_data['properties']['lat']
print(f"Country: {country}, Longitude: {longtitude}, Latitude: {latitude}")
