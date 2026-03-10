"""
Weather API Service for Smart Agriculture System
Provides realistic weather data with OpenWeatherMap API integration
"""

import requests
from datetime import datetime, timedelta
import random
import json

class WeatherService:
    """Main weather service class"""
    
    def __init__(self, api_key="DEMO_KEY"):
        self.api_key = api_key
        self.base_url = "http://api.openweathermap.org/data/2.5"
        self.use_demo = (api_key == "DEMO_KEY")
        
    def get_current_weather(self, city, country=""):
        """Get current weather data"""
        if self.use_demo:
            return self._generate_realistic_weather(city, country)
        
        try:
            params = {
                'q': f"{city},{country}" if country else city,
                'appid': self.api_key,
                'units': 'metric'
            }
            response = requests.get(f"{self.base_url}/weather", params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_current_weather(data)
            else:
                return self._generate_realistic_weather(city, country)
        except:
            return self._generate_realistic_weather(city, country)
    
    def get_forecast(self, city, country="", days=5):
        """Get weather forecast"""
        if self.use_demo:
            return self._generate_realistic_forecast(city, country, days)
        
        try:
            params = {
                'q': f"{city},{country}" if country else city,
                'appid': self.api_key,
                'units': 'metric',
                'cnt': days * 8  # 3-hour intervals
            }
            response = requests.get(f"{self.base_url}/forecast", params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_forecast(data)
            else:
                return self._generate_realistic_forecast(city, country, days)
        except:
            return self._generate_realistic_forecast(city, country, days)
    
    def _generate_realistic_weather(self, city, country):
        """Generate realistic demo weather data"""
        # Base temperatures by region/country
        region_temps = {
            'IN': (25, 35, 60),  # India: min, max, avg_humidity
            'US': (15, 28, 55),  # USA
            'UK': (10, 20, 70),  # United Kingdom
            'AU': (20, 32, 50),  # Australia
            'CN': (18, 28, 60),  # China
            'BR': (22, 30, 75),  # Brazil
            'JP': (15, 25, 65),  # Japan
            'DE': (8, 18, 65),   # Germany
            'FR': (10, 22, 60),  # France
            'CA': (5, 20, 60),   # Canada
        }
        
        # Get temperature range for country or use default
        min_temp, max_temp, base_humidity = region_temps.get(country.upper(), (20, 30, 60))
        
        # Add daily variation
        hour = datetime.now().hour
        temp_variation = -5 if hour < 6 or hour > 20 else 0
        temp_variation += random.uniform(-3, 3)
        
        temperature = random.uniform(min_temp, max_temp) + temp_variation
        feels_like = temperature + random.uniform(-2, 4)
        humidity = base_humidity + random.randint(-15, 15)
        
        # Weather conditions based on humidity and temperature
        if humidity > 80:
            weather = random.choice(['Rain', 'Drizzle', 'Thunderstorm'])
            description = {
                'Rain': 'light rain',
                'Drizzle': 'light drizzle',
                'Thunderstorm': 'thunderstorm with rain'
            }[weather]
            clouds = random.randint(70, 100)
        elif humidity > 60:
            weather = 'Clouds'
            description = random.choice(['few clouds', 'scattered clouds', 'broken clouds'])
            clouds = random.randint(40, 80)
        else:
            weather = 'Clear'
            description = 'clear sky'
            clouds = random.randint(0, 30)
        
        return {
            'temperature': round(temperature, 1),
            'feels_like': round(feels_like, 1),
            'humidity': max(30, min(100, humidity)),
            'pressure': random.randint(1005, 1025),
            'wind_speed': round(random.uniform(2, 15), 1),
            'wind_direction': random.randint(0, 360),
            'clouds': clouds,
            'weather': weather,
            'description': description,
            'sunrise': datetime.now().replace(hour=6, minute=random.randint(0, 30)),
            'sunset': datetime.now().replace(hour=18, minute=random.randint(0, 45)),
            'visibility': random.randint(8000, 10000),
            'location': f"{city}, {country.upper()}" if country else city,
            'timestamp': datetime.now()
        }
    
    def _generate_realistic_forecast(self, city, country, days):
        """Generate realistic forecast data"""
        forecasts = []
        current = datetime.now()
        
        # Get base weather
        base_weather = self._generate_realistic_weather(city, country)
        base_temp = base_weather['temperature']
        
        for day in range(days):
            # Daily temperature variation
            day_variation = random.uniform(-5, 5)
            
            for hour in range(0, 24, 3):  # 3-hour intervals
                forecast_time = current + timedelta(days=day, hours=hour)
                
                # Hour-based temperature adjustment
                hour_of_day = forecast_time.hour
                if 6 <= hour_of_day <= 12:
                    temp_adj = random.uniform(0, 5)
                elif 12 < hour_of_day <= 18:
                    temp_adj = random.uniform(3, 8)
                elif 18 < hour_of_day <= 22:
                    temp_adj = random.uniform(0, 3)
                else:
                    temp_adj = random.uniform(-5, 0)
                
                temperature = base_temp + day_variation + temp_adj
                humidity = base_weather['humidity'] + random.randint(-10, 10)
                
                # Weather conditions
                if humidity > 75:
                    weather = random.choice(['Rain', 'Drizzle', 'Clouds'])
                    rain_prob = random.randint(60, 90)
                elif humidity > 60:
                    weather = 'Clouds'
                    rain_prob = random.randint(20, 50)
                else:
                    weather = random.choice(['Clear', 'Clouds'])
                    rain_prob = random.randint(0, 20)
                
                forecasts.append({
                    'datetime': forecast_time,
                    'temperature': round(temperature, 1),
                    'feels_like': round(temperature + random.uniform(-2, 3), 1),
                    'humidity': max(30, min(100, humidity)),
                    'pressure': random.randint(1005, 1025),
                    'wind_speed': round(random.uniform(2, 12), 1),
                    'weather': weather,
                    'description': self._get_description(weather),
                    'clouds': random.randint(20, 90) if weather != 'Clear' else random.randint(0, 30),
                    'rain_probability': rain_prob
                })
        
        return forecasts
    
    def _get_description(self, weather):
        """Get weather description"""
        descriptions = {
            'Clear': 'clear sky',
            'Clouds': random.choice(['few clouds', 'scattered clouds', 'broken clouds']),
            'Rain': random.choice(['light rain', 'moderate rain']),
            'Drizzle': 'light drizzle',
            'Thunderstorm': 'thunderstorm'
        }
        return descriptions.get(weather, 'clear sky')
    
    def get_agricultural_advisory(self, weather):
        """Get agricultural recommendations based on weather"""
        advisories = {
            'irrigation': [],
            'crop_care': [],
            'warnings': [],
            'best_activities': []
        }
        
        temp = weather['temperature']
        humidity = weather['humidity']
        wind = weather['wind_speed']
        
        # Irrigation advice
        if humidity < 40:
            advisories['irrigation'].append("🚿 High evaporation rate - increase irrigation frequency")
        elif humidity > 80:
            advisories['irrigation'].append("💧 High humidity - reduce irrigation to prevent fungal diseases")
        else:
            advisories['irrigation'].append("✅ Optimal conditions for standard irrigation schedule")
        
        if temp > 35:
            advisories['irrigation'].append("🔥 High temperature - consider morning/evening watering")
        
        # Crop care
        if temp > 30 and humidity < 50:
            advisories['crop_care'].append("🌡️ Heat stress alert - monitor crop health closely")
        
        if wind > 10:
            advisories['crop_care'].append("💨 Strong winds - check for crop damage and secure equipment")
        
        if weather['weather'] == 'Rain':
            advisories['crop_care'].append("🌧️ Rain expected - postpone fertilizer application")
        
        # Warnings
        if temp > 38:
            advisories['warnings'].append("⚠️ Extreme heat - avoid working during peak hours (11 AM - 3 PM)")
        
        if weather['weather'] == 'Thunderstorm':
            advisories['warnings'].append("⛈️ Thunderstorm warning - avoid open fields and water areas")
        
        if wind > 15:
            advisories['warnings'].append("💨 High wind alert - secure loose equipment and structures")
        
        # Best activities
        if 15 <= temp <= 28 and weather['weather'] in ['Clear', 'Clouds'] and wind < 8:
            advisories['best_activities'].append("✅ Ideal conditions for spraying pesticides/fertilizers")
            advisories['best_activities'].append("✅ Good conditions for harvesting")
            advisories['best_activities'].append("✅ Suitable for planting and field work")
        
        if weather['weather'] == 'Clear' and humidity > 40:
            advisories['best_activities'].append("✅ Good day for irrigation system maintenance")
        
        return advisories
    
    def get_weekly_summary(self, forecast):
        """Get weekly weather summary"""
        if not forecast:
            return {
                'avg_temp': 0, 'min_temp': 0, 'max_temp': 0,
                'avg_humidity': 0, 'rainy_days': 0, 'total_forecasts': 0
            }
        
        temps = [f['temperature'] for f in forecast]
        humidities = [f['humidity'] for f in forecast]
        rainy = len([f for f in forecast if f['rain_probability'] > 50])
        
        return {
            'avg_temp': round(sum(temps) / len(temps), 1),
            'min_temp': round(min(temps), 1),
            'max_temp': round(max(temps), 1),
            'avg_humidity': round(sum(humidities) / len(humidities), 1),
            'rainy_days': rainy,
            'total_forecasts': len(forecast)
        }
    
    def _parse_current_weather(self, data):
        """Parse API response for current weather"""
        return {
            'temperature': data['main']['temp'],
            'feels_like': data['main']['feels_like'],
            'humidity': data['main']['humidity'],
            'pressure': data['main']['pressure'],
            'wind_speed': data['wind']['speed'],
            'wind_direction': data['wind'].get('deg', 0),
            'clouds': data['clouds']['all'],
            'weather': data['weather'][0]['main'],
            'description': data['weather'][0]['description'],
            'sunrise': datetime.fromtimestamp(data['sys']['sunrise']),
            'sunset': datetime.fromtimestamp(data['sys']['sunset']),
            'visibility': data.get('visibility', 10000),
            'location': f"{data['name']}, {data['sys']['country']}",
            'timestamp': datetime.now()
        }
    
    def _parse_forecast(self, data):
        """Parse API response for forecast"""
        forecasts = []
        for item in data['list']:
            forecasts.append({
                'datetime': datetime.fromtimestamp(item['dt']),
                'temperature': item['main']['temp'],
                'feels_like': item['main']['feels_like'],
                'humidity': item['main']['humidity'],
                'pressure': item['main']['pressure'],
                'wind_speed': item['wind']['speed'],
                'weather': item['weather'][0]['main'],
                'description': item['weather'][0]['description'],
                'clouds': item['clouds']['all'],
                'rain_probability': int(item.get('pop', 0) * 100)
            })
        return forecasts


class WeatherAlertSystem:
    """Weather alert system for agriculture"""
    
    def __init__(self, weather_service):
        self.ws = weather_service
    
    def check_alerts(self, weather):
        """Check for weather alerts"""
        alerts = []
        
        temp = weather['temperature']
        humidity = weather['humidity']
        wind = weather['wind_speed']
        
        # Temperature alerts
        if temp > 40:
            alerts.append({
                'type': 'EXTREME_HEAT',
                'severity': 'HIGH',
                'message': f'Extreme heat warning: {temp}°C',
                'action': 'Avoid outdoor work, ensure adequate hydration for crops and workers'
            })
        elif temp > 35:
            alerts.append({
                'type': 'HIGH_HEAT',
                'severity': 'MEDIUM',
                'message': f'High temperature alert: {temp}°C',
                'action': 'Monitor crop stress, increase irrigation if needed'
            })
        
        if temp < 5:
            alerts.append({
                'type': 'FROST_WARNING',
                'severity': 'HIGH',
                'message': f'Frost risk: {temp}°C',
                'action': 'Protect sensitive crops, cover young plants'
            })
        
        # Humidity alerts
        if humidity > 85:
            alerts.append({
                'type': 'HIGH_HUMIDITY',
                'severity': 'MEDIUM',
                'message': f'Very high humidity: {humidity}%',
                'action': 'Monitor for fungal diseases, ensure good air circulation'
            })
        elif humidity < 30:
            alerts.append({
                'type': 'LOW_HUMIDITY',
                'severity': 'MEDIUM',
                'message': f'Very low humidity: {humidity}%',
                'action': 'Increase irrigation, monitor for drought stress'
            })
        
        # Wind alerts
        if wind > 20:
            alerts.append({
                'type': 'HIGH_WIND',
                'severity': 'HIGH',
                'message': f'High wind warning: {wind} m/s',
                'action': 'Secure equipment and structures, delay spraying operations'
            })
        elif wind > 12:
            alerts.append({
                'type': 'MODERATE_WIND',
                'severity': 'LOW',
                'message': f'Moderate wind: {wind} m/s',
                'action': 'Not ideal for spraying, monitor for crop damage'
            })
        
        # Weather condition alerts
        if weather['weather'] == 'Thunderstorm':
            alerts.append({
                'type': 'THUNDERSTORM',
                'severity': 'HIGH',
                'message': 'Thunderstorm in area',
                'action': 'Seek shelter, avoid working in open fields and near water'
            })
        
        return alerts
    
    def get_farming_suitability(self, weather):
        """Rate suitability for farming activities"""
        temp = weather['temperature']
        humidity = weather['humidity']
        wind = weather['wind_speed']
        condition = weather['weather']
        
        suitability = {}
        
        # Field work suitability
        if condition in ['Clear', 'Clouds'] and 15 <= temp <= 30 and wind < 10:
            suitability['field_work'] = {'rating': 'Excellent', 'score': 5}
        elif condition == 'Rain' or wind > 15:
            suitability['field_work'] = {'rating': 'Poor', 'score': 1}
        else:
            suitability['field_work'] = {'rating': 'Fair', 'score': 3}
        
        # Irrigation suitability
        if humidity > 80:
            suitability['irrigation'] = {'rating': 'Not Recommended', 'score': 1}
        elif humidity < 40 or temp > 32:
            suitability['irrigation'] = {'rating': 'Essential', 'score': 5}
        else:
            suitability['irrigation'] = {'rating': 'Optional', 'score': 3}
        
        # Spraying suitability
        if condition in ['Clear', 'Clouds'] and 18 <= temp <= 28 and wind < 6 and humidity > 50:
            suitability['spraying'] = {'rating': 'Ideal', 'score': 5}
        elif condition == 'Rain' or wind > 10 or temp > 32:
            suitability['spraying'] = {'rating': 'Not Recommended', 'score': 1}
        else:
            suitability['spraying'] = {'rating': 'Fair', 'score': 3}
        
        # Harvesting suitability
        if condition == 'Clear' and humidity < 70 and wind < 8:
            suitability['harvesting'] = {'rating': 'Excellent', 'score': 5}
        elif condition == 'Rain':
            suitability['harvesting'] = {'rating': 'Poor', 'score': 1}
        else:
            suitability['harvesting'] = {'rating': 'Good', 'score': 4}
        
        return suitability


def get_weather_icon(condition):
    """Get weather icon emoji"""
    icons = {
        'clear': '☀️',
        'clouds': '☁️',
        'rain': '🌧️',
        'drizzle': '🌦️',
        'thunderstorm': '⛈️',
        'snow': '❄️',
        'mist': '🌫️',
        'fog': '🌫️'
    }
    return icons.get(condition.lower(), '🌤️')


# Popular cities database
POPULAR_CITIES = {
    'India': ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune', 'Ahmedabad'],
    'United States': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia'],
    'United Kingdom': ['London', 'Manchester', 'Birmingham', 'Leeds', 'Glasgow', 'Liverpool'],
    'Australia': ['Sydney', 'Melbourne', 'Brisbane', 'Perth', 'Adelaide', 'Canberra'],
    'China': ['Beijing', 'Shanghai', 'Guangzhou', 'Shenzhen', 'Chengdu', 'Hangzhou'],
    'Brazil': ['São Paulo', 'Rio de Janeiro', 'Brasília', 'Salvador', 'Fortaleza'],
    'Japan': ['Tokyo', 'Osaka', 'Kyoto', 'Yokohama', 'Nagoya', 'Sapporo'],
    'Germany': ['Berlin', 'Munich', 'Hamburg', 'Frankfurt', 'Cologne', 'Stuttgart'],
    'France': ['Paris', 'Marseille', 'Lyon', 'Toulouse', 'Nice', 'Nantes'],
    'Canada': ['Toronto', 'Montreal', 'Vancouver', 'Calgary', 'Edmonton', 'Ottawa']
}

COUNTRY_CODES = {
    'India': 'IN',
    'United States': 'US',
    'United Kingdom': 'UK',
    'Australia': 'AU',
    'China': 'CN',
    'Brazil': 'BR',
    'Japan': 'JP',
    'Germany': 'DE',
    'France': 'FR',
    'Canada': 'CA'
}
