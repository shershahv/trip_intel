from dataclasses import dataclass
import requests
from requests.exceptions import HTTPError, Timeout, ConnectionError, JSONDecodeError
import json


@dataclass
class DailyForecast:
    date: str
    temperature_max: float
    temperature_min: float
    weather_condition:str


@dataclass
class WeatherForecast:
    latitude: float
    longitude: float
    timezone: str
    daily_forecasts: list[DailyForecast]

class WeatherClientError(Exception):
    pass


class WeatherClient:
    ''' This class is responsible for interacting with the Open-Meteo API to fetch weather forecasts based on latitude and longitude. It handles API requests, response parsing, and error handling. '''
    def __init__(self, api_timeout=10):
        self.api_url = "https://api.open-meteo.com/v1/forecast"
        self.api_timeout = api_timeout

    def get_weather(self, latitude, longitude):
        try:
            response = requests.get(
                self.api_url,
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "forecast_days": 15,
                    "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum",
                    "timezone": "auto",

                },
                timeout=self.api_timeout,
            )

            response.raise_for_status()

            response_json = response.json()
            parsed_forecast = self.parse_forecast(response_json)
            return parsed_forecast

        except JSONDecodeError as json_err:
            raise WeatherClientError("Weather Service JSON Decode Error") from json_err

        except HTTPError as http_err:
            raise WeatherClientError(
                f"Weather Service HTTP Error: {response.status_code} {str(http_err)}"
            ) from http_err

        except Timeout as timeout_err:
            raise WeatherClientError(f"Weather Service Timeout Error") from timeout_err

        except ConnectionError as conn_err:
            raise WeatherClientError(
                "Could Not Connect to the Weather Service"
            ) from conn_err



    def parse_forecast(self, response_json):
        lat = response_json['latitude']
        lon = response_json['longitude']
        timezone = response_json['timezone']

        days_list = response_json['daily']['time']
        min_temp_list = response_json['daily']['temperature_2m_min']
        max_temp_list = response_json['daily']['temperature_2m_max']
        weather_code_list = response_json['daily']['weather_code']


        
        daily_forecasts = []
        for index, date in enumerate(days_list):
            min_temp = min_temp_list[index]
            max_temp = max_temp_list[index]
            code = weather_code_list[index]
            condition = self.get_weather_condition(code=code)

    
            daily_forecast = DailyForecast(date=date, temperature_min=min_temp, temperature_max=max_temp, weather_condition=condition)
            daily_forecasts.append(daily_forecast)
            print(condition)
        return WeatherForecast(latitude=lat, longitude=lon, timezone=timezone, daily_forecasts=daily_forecasts)
            



    def get_weather_condition(self,code):
        condition = ''
        
        # Open-Meteo's daily weather_code represents the most severe weather condition for that day using WMO codes:
            # • Sunny / Clear: 0 (clear sky) or 1 (mainly clear)
            # • Cloudy: 2 (partly cloudy) or 3 (overcast)
            # • Rainy: 51–57 (drizzle / freezing drizzle), 61–67 (rain / freezing rain), 80–82 (rain showers), or 95–99 (thunderstorms)
            # • Other codes: 45, 48 (fog) and 71–77, 85–86 (snow/ice)
            # 
        if code in (0, 1):
            condition = "Sunny"
        elif code in (2, 3):
            condition = "Cloudy"
        elif code in (45,48):
            condition="Foggy"
        elif code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99) and code not in range(71, 78) and code not in (85, 86):
            condition = "Rainy"
        else:
            condition = "Snowy"

        return condition


