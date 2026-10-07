from models import Trips

class TripService:
    '''' This class is responsible for handling trip-related operations, including searching for destinations and creating trips. It interacts with the GeocodingClient to retrieve destination information.'''
    def __init__(self, geocoding_client):
        self.geocoding_client = geocoding_client

    def search_destination(self, location):
        destination_results = self.geocoding_client.search(location)
        return destination_results
        

    def create_trip(self,trip_name, trip_destination, trip_start_date, trip_end_date, trip_budget, currency, user):
        trip = Trips(
            trip_name=trip_name,
            trip_destination=trip_destination.name,
            country=trip_destination.country,
            state=trip_destination.state,
            longitude=trip_destination.longitude,
            latitude=trip_destination.latitude,
            start_date=trip_start_date,
            end_date=trip_end_date,
            budget=trip_budget,
            currency=currency,
            user=user
        )

        
        return trip