class WeatherService:
    ''' This class is responsible for providing weather forecasts for a given location. It uses the WeatherClient to fetch weather data and processes it to return relevant information for a specific trip. '''

    def __init__(self,weather_client):
        self.weather_client = weather_client

    def get_trip_weather_forecast(self, trip):
        
            latitude = trip.latitude
            longitude = trip.longitude
            forecast = self.weather_client.get_weather(latitude, longitude)
            return forecast
