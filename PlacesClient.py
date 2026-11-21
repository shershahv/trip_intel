import requests

class PlacesClient:
    def __init__(self, api_key, timeout=10):
        self.base_url = "https://api.opentripmap.com/0.1/en/places/radius"
        self.api_key = api_key
        self.timeout = timeout

    def search_nearby(self, latitude, longitude):
        response = requests.get(
            url=self.base_url,
            params= {
                "lang":"en",
                "radius": 50000,
                "lon":longitude,
                "lat": latitude,
                "rate":2,
                "limit":20,
                "apikey":self.api_key
            },timeout=self.timeout
        )

        print(response.json())
        return response.json()



