class PlacesService:
    def __init__(self,places_client):
        self.places_client = places_client
        
        
    def get_nearby_places(self,trip):
        result = self.places_client.search_nearby(trip.latitude , trip.longitude)
        return result