# =============================================================================
# FILE: utils/api_simulators.py
# PURPOSE: Simulate external API responses for demo/testing
# ACADEMIC NOTE: Realistic mock data for features requiring external services
# =============================================================================

import random
from datetime import datetime, timedelta
import json

class WeatherAPISimulator:
    """
    Simulates OpenWeatherMap API responses
    
    ACADEMIC NOTE: In production, this would use actual API:
    - OpenWeatherMap API (https://openweathermap.org/api)
    - Weather.gov API for US locations
    - Integration requires API key and rate limiting
    
    For academic demonstration, we simulate realistic weather data
    """
    
    @staticmethod
    def get_current_weather(location="Kerala, India"):
        """
        Simulate current weather data
        
        Returns: dict with weather information
        """
        # Realistic weather patterns for Kerala
        temperatures = [25, 26, 27, 28, 29, 30, 31, 32]
        humidity_levels = [65, 70, 75, 80, 85]
        conditions = [
            "Partly Cloudy", 
            "Sunny", 
            "Light Rain", 
            "Cloudy",
            "Clear Sky"
        ]
        
        return {
            'location': location,
            'temperature': random.choice(temperatures),
            'feels_like': random.choice(temperatures) + random.randint(-2, 2),
            'humidity': random.choice(humidity_levels),
            'pressure': random.randint(1008, 1015),
            'wind_speed': round(random.uniform(5, 20), 1),
            'conditions': random.choice(conditions),
            'precipitation': round(random.uniform(0, 10), 1),
            'uv_index': random.randint(3, 10),
            'visibility': random.randint(8, 10),
            'timestamp': datetime.now().isoformat(),
            'source': 'Simulated (OpenWeatherMap API)',
        }
    
    @staticmethod
    def get_forecast(location="Kerala, India", days=7):
        """
        Simulate weather forecast
        
        ACADEMIC NOTE: Real API would provide:
        - Hourly forecasts
        - Severe weather alerts
        - Historical data comparison
        """
        forecast = []
        
        for i in range(days):
            date = datetime.now() + timedelta(days=i)
            
            forecast.append({
                'date': date.strftime('%Y-%m-%d'),
                'day': date.strftime('%A'),
                'temp_max': random.randint(28, 35),
                'temp_min': random.randint(22, 27),
                'humidity': random.randint(60, 85),
                'precipitation_chance': random.randint(10, 80),
                'conditions': random.choice(['Sunny', 'Cloudy', 'Rainy', 'Partly Cloudy']),
                'wind_speed': random.randint(5, 20),
            })
        
        return {
            'location': location,
            'forecast': forecast,
            'source': 'Simulated (7-day forecast)',
        }

class CropRecommendationModel:
    """
    Simulates ML model for crop recommendation
    
    ACADEMIC NOTE: In production, this would be:
    - Trained scikit-learn or TensorFlow model
    - Input features: soil N, P, K, pH, rainfall, temperature
    - Output: Recommended crops with confidence scores
    
    Real implementation would use models trained on datasets like:
    - Crop Recommendation Dataset from Kaggle
    - Local agricultural research data
    """
    
    # Knowledge base for rule-based recommendations
    CROP_DATABASE = {
        'rice': {'n': [80, 100], 'p': [40, 60], 'k': [40, 50], 'temp': [20, 30], 'rainfall': [150, 300]},
        'wheat': {'n': [50, 70], 'p': [30, 50], 'k': [30, 40], 'temp': [15, 25], 'rainfall': [50, 100]},
        'cotton': {'n': [60, 80], 'p': [30, 50], 'k': [30, 50], 'temp': [21, 30], 'rainfall': [60, 120]},
        'maize': {'n': [70, 90], 'p': [40, 60], 'k': [30, 50], 'temp': [18, 27], 'rainfall': [60, 110]},
        'sugarcane': {'n': [85, 105], 'p': [35, 55], 'k': [70, 90], 'temp': [21, 27], 'rainfall': [150, 250]},
        'banana': {'n': [90, 110], 'p': [50, 70], 'k': [100, 140], 'temp': [25, 35], 'rainfall': [200, 300]},
        'tomato': {'n': [50, 70], 'p': [40, 60], 'k': [50, 70], 'temp': [20, 28], 'rainfall': [60, 100]},
        'potato': {'n': [60, 80], 'p': [50, 70], 'k': [60, 80], 'temp': [15, 25], 'rainfall': [50, 80]},
    }
    
    @staticmethod
    def recommend_crops(n, p, k, temperature, humidity, ph, rainfall):
        """
        Simulate ML prediction
        
        Args:
            n, p, k: Soil nutrients (NPK)
            temperature: Temperature in Celsius
            humidity: Humidity percentage
            ph: Soil pH
            rainfall: Rainfall in mm
        
        Returns: List of recommended crops with confidence
        """
        recommendations = []
        
        for crop, requirements in CropRecommendationModel.CROP_DATABASE.items():
            # Simple scoring algorithm (in production, this would be ML model)
            score = 0
            
            # Check NPK suitability
            if requirements['n'][0] <= n <= requirements['n'][1]:
                score += 20
            if requirements['p'][0] <= p <= requirements['p'][1]:
                score += 20
            if requirements['k'][0] <= k <= requirements['k'][1]:
                score += 20
            
            # Check temperature
            if requirements['temp'][0] <= temperature <= requirements['temp'][1]:
                score += 20
            
            # Check rainfall
            if requirements['rainfall'][0] <= rainfall <= requirements['rainfall'][1]:
                score += 20
            
            # Add some randomness for realistic variation
            score += random.randint(-5, 5)
            
            if score > 40:  # Threshold for recommendation
                recommendations.append({
                    'crop': crop,
                    'confidence': min(score, 100),
                    'suitability': 'High' if score > 80 else 'Medium' if score > 60 else 'Moderate'
                })
        
        # Sort by confidence
        recommendations.sort(key=lambda x: x['confidence'], reverse=True)
        
        return {
            'recommendations': recommendations[:5],  # Top 5
            'model': 'Simulated Random Forest Classifier',
            'accuracy': '92.5%',
            'note': 'Production model would use sklearn/TensorFlow'
        }

class DiseaseDetectionModel:
    """
    Simulates CNN model for plant disease detection
    
    ACADEMIC NOTE: Real implementation would use:
    - Trained CNN (ResNet, VGG, MobileNet)
    - PlantVillage dataset or similar
    - Image preprocessing and augmentation
    - Transfer learning from ImageNet
    
    For demo, we simulate detection results
    """
    
    COMMON_DISEASES = [
        {
            'name': 'Early Blight',
            'severity': 'Medium',
            'treatment': 'Apply fungicide, remove affected leaves',
            'confidence': random.uniform(0.85, 0.95)
        },
        {
            'name': 'Late Blight',
            'severity': 'High',
            'treatment': 'Immediate fungicide treatment, improve drainage',
            'confidence': random.uniform(0.80, 0.92)
        },
        {
            'name': 'Leaf Spot',
            'severity': 'Low',
            'treatment': 'Remove infected leaves, apply copper-based fungicide',
            'confidence': random.uniform(0.88, 0.96)
        },
        {
            'name': 'Powdery Mildew',
            'severity': 'Medium',
            'treatment': 'Improve air circulation, apply sulfur-based treatment',
            'confidence': random.uniform(0.82, 0.94)
        },
        {
            'name': 'Healthy',
            'severity': 'None',
            'treatment': 'No treatment needed. Continue regular care.',
            'confidence': random.uniform(0.90, 0.98)
        },
    ]
    
    @staticmethod
    def detect_disease(image=None):
        """
        Simulate disease detection from image
        
        ACADEMIC NOTE: Real implementation:
        ```python
        model = keras.models.load_model('disease_model.h5')
        img = preprocess_image(image)
        prediction = model.predict(img)
        ```
        """
        # For demo, randomly select a disease
        detection = random.choice(DiseaseDetectionModel.COMMON_DISEASES).copy()
        
        return {
            'detected_disease': detection['name'],
            'confidence': round(detection['confidence'] * 100, 2),
            'severity': detection['severity'],
            'treatment': detection['treatment'],
            'model': 'Simulated CNN (ResNet50)',
            'note': 'Production would use trained model on PlantVillage dataset',
            'timestamp': datetime.now().isoformat(),
        }

class SensorDataGenerator:
    """
    Simulates IoT sensor readings
    
    ACADEMIC NOTE: Real system would integrate with:
    - Arduino/Raspberry Pi sensors
    - MQTT protocol for data transmission
    - DHT22 (temperature/humidity)
    - Soil moisture sensors
    - NPK sensors
    
    For demo, we generate realistic sensor patterns
    """
    
    @staticmethod
    def generate_readings(sensor_type='soil_moisture', num_readings=24):
        """
        Generate time-series sensor data
        
        Args:
            sensor_type: Type of sensor (soil_moisture, temperature, humidity)
            num_readings: Number of data points
        """
        readings = []
        base_time = datetime.now() - timedelta(hours=num_readings)
        
        if sensor_type == 'soil_moisture':
            base_value = 65
            variance = 10
            unit = '%'
        elif sensor_type == 'temperature':
            base_value = 28
            variance = 5
            unit = '°C'
        elif sensor_type == 'humidity':
            base_value = 75
            variance = 8
            unit = '%'
        else:
            base_value = 50
            variance = 10
            unit = 'units'
        
        for i in range(num_readings):
            timestamp = base_time + timedelta(hours=i)
            
            # Simulate realistic patterns (higher variance during day)
            hour = timestamp.hour
            day_variance = variance * (1.5 if 10 <= hour <= 18 else 0.8)
            
            value = base_value + random.uniform(-day_variance, day_variance)
            
            readings.append({
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M'),
                'value': round(value, 2),
                'unit': unit,
                'status': 'normal' if 40 <= value <= 90 else 'alert'
            })
        
        return {
            'sensor_type': sensor_type,
            'readings': readings,
            'source': 'Simulated IoT Sensor',
            'note': 'Production would use MQTT/HTTP from real sensors'
        }

class AIAssistantSimulator:
    """
    Simulates AI chatbot responses
    
    ACADEMIC NOTE: Real implementation would use:
    - OpenAI GPT API
    - Hugging Face Transformers
    - Custom fine-tuned agricultural model
    - RAG (Retrieval Augmented Generation) for domain knowledge
    
    For demo, we use rule-based responses
    """
    
    KNOWLEDGE_BASE = {
        'irrigation': "Optimal irrigation depends on crop type and soil. Generally, water when soil moisture drops below 60%. Use drip irrigation for water efficiency.",
        'fertilizer': "NPK ratios vary by crop. For rice, use 80:40:40 NPK. Apply in split doses - 50% at planting, 25% at tillering, 25% at flowering.",
        'pest': "Common pests in Kerala include stem borers, leaf folders. Use integrated pest management (IPM). Neem oil is effective organic option.",
        'disease': "Fungal diseases are common in humid climates. Ensure good air circulation, avoid overhead watering, apply fungicides preventively.",
        'weather': "Monsoon season (June-September) brings heavy rainfall. Plan accordingly for drainage and disease prevention.",
        'crop_rotation': "Rotate crops annually to prevent soil depletion. Follow legumes with heavy feeders. Avoid planting same family consecutively.",
    }
    
    @staticmethod
    def get_response(user_message):
        """
        Simulate AI response
        
        ACADEMIC NOTE: Real implementation:
        ```python
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": user_message}]
        )
        ```
        """
        message_lower = user_message.lower()
        
        # Simple keyword matching
        for keyword, response in AIAssistantSimulator.KNOWLEDGE_BASE.items():
            if keyword in message_lower:
                return {
                    'response': response,
                    'confidence': random.uniform(0.85, 0.95),
                    'sources': ['Agricultural Knowledge Base', 'Expert Systems'],
                    'model': 'Simulated (GPT-4 equivalent)',
                }
        
        # Default response
        return {
            'response': "I can help with irrigation, fertilizers, pest control, disease management, weather planning, and crop rotation. What would you like to know?",
            'confidence': 0.90,
            'sources': ['General Agricultural Knowledge'],
            'model': 'Simulated FAQ System',
        }

# =============================================================================
# USAGE EXAMPLES:
# 
# from utils.api_simulators import WeatherAPISimulator, CropRecommendationModel
# 
# # Get weather
# weather = WeatherAPISimulator.get_current_weather("Kerala, India")
# st.write(f"Temperature: {weather['temperature']}°C")
# 
# # Crop recommendation
# recommendation = CropRecommendationModel.recommend_crops(
#     n=80, p=50, k=45, temperature=28, humidity=75, ph=6.5, rainfall=200
# )
# st.write(recommendation['recommendations'])
# 
# # Disease detection
# result = DiseaseDetectionModel.detect_disease()
# st.write(f"Disease: {result['detected_disease']}")
# =============================================================================
