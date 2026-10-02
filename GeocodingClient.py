import json
import os

import requests
from dotenv import load_dotenv
from requests.exceptions import HTTPError, Timeout

load_dotenv()

geoapify_api_key = os.getenv("GEOAPIFY_API_KEY")


class GeocodingClient:
    def __init__(self, api_key,api_timeout=10):
        self.api_key = api_key
        self.api_url = "https://api.geoapify.com/v1/geocode/search"
        self.api_timeout = api_timeout

    def search(self,location):
        try:
            response = requests.get(
                    self.api_url,
                    params={"text": location, "apiKey": self.api_key},
                    timeout=self.api_timeout  
                )
            response.raise_for_status() # Raise an exception for HTTP errors
        except HTTPError as http_err:
            print(f"HTTP error occurred: {http_err}")
            raise
        except Timeout as timeout_err:
            print(f"Request timed out: {timeout_err}")
            raise
        

        try:
            response_json = response.json()
            
        except json.JSONDecodeError:
            print("Error: Failed to decode JSON response")
            raise

        return self.parse_results(response_json)



    def parse_results(self, response_json):
        location_results = []
        if response_json.get("features"):
            for location in response_json.get("features"):
                properties = location.get("properties")
                name = properties.get("name")
                country = properties.get("country")
                state = properties.get("state")
                longitude = properties.get("lon")
                latitude = properties.get("lat")
                result_type = properties.get("result_type")
                formatted = properties.get("formatted")
                location_results.append(
                    {
                        "name": name,
                        "country": country,
                        "state": state,
                        "longitude": longitude,
                        "latitude": latitude,
                        "result_type": result_type,
                        "formatted": formatted,
                    }
                )
        return location_results

    
        


    
client = GeocodingClient(api_key=geoapify_api_key)
results = client.search("Springfield")
for result in results:
    print(
        f"Name: {result['name']}, Country: {result['country']}, State: {result['state']}, Longitude: {result['longitude']}, Latitude: {result['latitude']}, Result Type: {result['result_type']}, Formatted: {result['formatted']}"
    )