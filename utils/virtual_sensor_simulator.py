"""
=============================================================================
FILE: utils/virtual_sensor_simulator.py
PURPOSE: Realistic virtual IoT sensor data generation for MCA project
ACADEMIC NOTE: Simulates physical sensors without hardware
=============================================================================

🏛️ ARCHITECTURAL LAYER: INTELLIGENCE LAYER (Data Simulation)
─────────────────────────────────────────────────────────────────────────

PURPOSE: Generate realistic, time-based sensor readings for agriculture

SIMULATES REAL IoT SENSORS:
  • DHT22 - Temperature & Humidity sensor
  • Soil Moisture Sensor (Capacitive)
  • BH1750 - Light Intensity sensor
  • Soil pH Sensor
  • Rain Gauge sensor
  • NPK Soil Nutrient sensor

ACADEMIC SIGNIFICANCE:
  → Demonstrates understanding of IoT sensor behavior
  → Shows time-series data patterns
  → Proves knowledge of agricultural parameters
  → No hardware costs for project demo

PRODUCTION EQUIVALENT:
  Real sensors → Arduino/Raspberry Pi → MQTT → Database
  For MCA demo: Virtual sensors → Direct Python → Database

=============================================================================
"""

import random
import math
from datetime import datetime, timedelta
import hashlib

class VirtualSensorSimulator:
    """
    Generate realistic agricultural sensor data
    
    ACADEMIC NOTE: This simulates data from physical IoT sensors
    that would be deployed in a real farm setting.
    
    Each sensor type follows realistic patterns:
    - Diurnal cycles (day/night variations)
    - Seasonal trends
    - Weather correlations
    - Physical constraints (realistic ranges)
    """
    
    def __init__(self, location="Kerala, India", seed_date=None):
        """
        Initialize virtual sensor network
        
        Args:
            location: Farm location (affects climate patterns)
            seed_date: Base date for reproducible readings
        """
        self.location = location
        self.seed_date = seed_date or datetime.now()
        
        # Sensor ID (unique identifier)
        self.sensor_id = self._generate_sensor_id()
        
        # Climate baseline for Kerala, India
        self.climate_baseline = {
            'temp_base': 28,      # Average temperature (°C)
            'humidity_base': 75,  # Average humidity (%)
            'rainfall_avg': 3000  # Annual rainfall (mm)
        }
        
        # Optimal ranges for crops (academic reference values)
        self.optimal_ranges = {
            'temperature': (20, 32),      # °C - Tropical crops
            'humidity': (60, 85),          # % - Kerala climate
            'soil_moisture': (60, 80),     # % - Most vegetables
            'light_intensity': (30000, 80000),  # lux - Full sun
            'soil_ph': (6.0, 7.5),        # pH - Slightly acidic
            'soil_npk_n': (40, 80),       # ppm - Nitrogen
            'soil_npk_p': (30, 60),       # ppm - Phosphorus
            'soil_npk_k': (40, 80),       # ppm - Potassium
        }
    
    def _generate_sensor_id(self):
        """Generate unique sensor ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        hash_obj = hashlib.md5(timestamp.encode())
        return f"AGRI-{hash_obj.hexdigest()[:8].upper()}"
    
    def _get_time_seed(self, current_time=None):
        """
        Generate deterministic seed based on time
        
        ACADEMIC NOTE: Uses minutes for variation within the hour
        while maintaining realistic patterns
        """
        if current_time is None:
            current_time = datetime.now()
        
        # Use date + hour + minute for variation within hour
        time_str = current_time.strftime('%Y-%m-%d-%H-%M')
        seed_hash = hashlib.md5(time_str.encode()).hexdigest()
        return int(seed_hash[:8], 16)
    
    def _get_hour_of_day(self, current_time=None):
        """Get current hour (0-23)"""
        if current_time is None:
            current_time = datetime.now()
        return current_time.hour
    
    def _get_day_of_year(self, current_time=None):
        """Get day of year (1-365)"""
        if current_time is None:
            current_time = datetime.now()
        return current_time.timetuple().tm_yday
    
    def _get_diurnal_factor(self, current_time=None):
        """
        Get day/night variation factor
        
        ACADEMIC NOTE: Simulates solar radiation cycle
        - Peak at noon (hour 12): factor = 1.0
        - Minimum at midnight: factor = 0.0
        - Smooth sinusoidal transition
        """
        hour = self._get_hour_of_day(current_time)
        # Sine wave: peaks at noon (12), minimum at midnight (0/24)
        factor = (math.sin((hour - 6) * math.pi / 12) + 1) / 2
        return max(0, min(1, factor))  # Clamp between 0 and 1
    
    def _get_seasonal_factor(self, current_time=None):
        """
        Get seasonal variation factor
        
        ACADEMIC NOTE: Kerala has monsoon seasons
        - Summer (March-May): Hot, dry
        - Monsoon (June-September): Wet, cooler
        - Post-monsoon (October-November): Moderate
        - Winter (December-February): Cool, dry
        """
        day = self._get_day_of_year(current_time)
        
        # Simplified seasonal model
        # Peak summer around day 120 (late April)
        # Peak monsoon around day 210 (late July)
        summer_factor = math.sin((day - 120) * 2 * math.pi / 365)
        monsoon_factor = math.sin((day - 210) * 2 * math.pi / 365)
        
        return {
            'summer': max(0, summer_factor),
            'monsoon': max(0, monsoon_factor)
        }
    
    def _add_sensor_noise(self, value, noise_percent=2):
        """
        Add realistic sensor noise
        
        ACADEMIC NOTE: Real sensors have measurement errors
        Typical sensor accuracy: ±2% (DHT22, soil sensors)
        """
        seed = self._get_time_seed()
        random.seed(seed)
        
        noise = value * (noise_percent / 100)
        adjustment = random.uniform(-noise, noise)
        
        return value + adjustment
    
    def generate_temperature(self, current_time=None):
        """
        Generate realistic temperature reading
        
        SENSOR: DHT22 Temperature Sensor
        RANGE: -40°C to 80°C (sensor spec)
        ACCURACY: ±0.5°C
        
        PATTERNS:
        - Higher during day (peak at noon)
        - Lower at night
        - Higher in summer months
        - Affected by humidity
        """
        base = self.climate_baseline['temp_base']
        
        # Diurnal variation (±5°C from base)
        diurnal = self._get_diurnal_factor(current_time)
        temp_variation = (diurnal - 0.5) * 10  # ±5°C swing
        
        # Seasonal variation
        seasonal = self._get_seasonal_factor(current_time)
        temp_variation += seasonal['summer'] * 4  # +4°C in summer
        temp_variation -= seasonal['monsoon'] * 3  # -3°C in monsoon
        
        temperature = base + temp_variation
        
        # Add sensor noise
        temperature = self._add_sensor_noise(temperature, noise_percent=1.5)
        
        # Clamp to realistic range for Kerala
        return round(max(18, min(38, temperature)), 1)
    
    def generate_humidity(self, current_time=None):
        """
        Generate realistic humidity reading
        
        SENSOR: DHT22 Humidity Sensor
        RANGE: 0-100% RH
        ACCURACY: ±2% RH
        
        PATTERNS:
        - Higher at night (dew formation)
        - Lower during hot day
        - Very high during monsoon
        - Inversely related to temperature
        """
        base = self.climate_baseline['humidity_base']
        
        # Inverse diurnal pattern (opposite of temperature)
        diurnal = self._get_diurnal_factor(current_time)
        humidity_variation = (0.5 - diurnal) * 20  # ±10% swing
        
        # Seasonal variation
        seasonal = self._get_seasonal_factor(current_time)
        humidity_variation += seasonal['monsoon'] * 15  # +15% in monsoon
        humidity_variation -= seasonal['summer'] * 8   # -8% in summer
        
        humidity = base + humidity_variation
        
        # Add sensor noise
        humidity = self._add_sensor_noise(humidity, noise_percent=2)
        
        # Clamp to valid range
        return round(max(40, min(95, humidity)), 1)
    
    def generate_soil_moisture(self, current_time=None):
        """
        Generate realistic soil moisture reading
        
        SENSOR: Capacitive Soil Moisture Sensor
        RANGE: 0-100% (relative)
        ACCURACY: ±3%
        
        PATTERNS:
        - Decreases slowly during day (evaporation)
        - Increases during rain
        - Affected by irrigation
        - Changes slower than air humidity
        """
        # Base soil moisture (well-irrigated field)
        base = 70
        
        # Slow diurnal variation (soil retains moisture)
        diurnal = self._get_diurnal_factor(current_time)
        moisture_variation = (0.5 - diurnal) * 10  # ±5% swing
        
        # Seasonal influence (monsoon increases)
        seasonal = self._get_seasonal_factor(current_time)
        moisture_variation += seasonal['monsoon'] * 12
        moisture_variation -= seasonal['summer'] * 8
        
        # Random irrigation events (20% chance during day)
        seed = self._get_time_seed(current_time)
        random.seed(seed)
        hour = self._get_hour_of_day(current_time)
        if 6 <= hour <= 18 and random.random() < 0.2:
            moisture_variation += random.uniform(5, 15)  # Irrigation boost
        
        soil_moisture = base + moisture_variation
        
        # Add sensor noise
        soil_moisture = self._add_sensor_noise(soil_moisture, noise_percent=3)
        
        return round(max(30, min(90, soil_moisture)), 1)
    
    def generate_light_intensity(self, current_time=None):
        """
        Generate realistic light intensity reading
        
        SENSOR: BH1750 Light Sensor
        RANGE: 0-65535 lux
        ACCURACY: ±20%
        
        PATTERNS:
        - Zero at night
        - Peak at noon (100,000 lux for direct sun)
        - Reduced during monsoon (clouds)
        - Follows solar radiation curve
        """
        hour = self._get_hour_of_day(current_time)
        
        # Night time (no light)
        if hour < 6 or hour > 18:
            return 0
        
        # Daytime - solar radiation curve
        diurnal = self._get_diurnal_factor(current_time)
        max_lux = 100000  # Peak sunlight
        
        light = max_lux * diurnal
        
        # Cloud cover effect (monsoon season)
        seasonal = self._get_seasonal_factor(current_time)
        cloud_reduction = seasonal['monsoon'] * 0.6  # 60% reduction in monsoon
        light *= (1 - cloud_reduction)
        
        # Add sensor noise (light sensors are noisy)
        light = self._add_sensor_noise(light, noise_percent=15)
        
        return int(max(0, min(100000, light)))
    
    def generate_soil_ph(self, current_time=None):
        """
        Generate realistic soil pH reading
        
        SENSOR: Analog Soil pH Sensor
        RANGE: 3.5-9.0 pH
        ACCURACY: ±0.2 pH
        
        PATTERNS:
        - Relatively stable (changes slowly)
        - Slightly more acidic during monsoon (rain)
        - Affected by fertilizer application
        """
        # Kerala soil is typically slightly acidic
        base_ph = 6.5
        
        # Slight seasonal variation
        seasonal = self._get_seasonal_factor(current_time)
        ph_variation = -seasonal['monsoon'] * 0.3  # More acidic in monsoon
        
        # Random fertilizer events (weekly cycle)
        seed = self._get_time_seed(current_time)
        random.seed(seed)
        if random.random() < 0.05:  # 5% chance
            ph_variation += random.uniform(-0.2, 0.3)
        
        soil_ph = base_ph + ph_variation
        
        # Add sensor noise (pH sensors less precise)
        soil_ph = self._add_sensor_noise(soil_ph, noise_percent=2)
        
        return round(max(5.5, min(7.5, soil_ph)), 1)
    
    def generate_rainfall(self, current_time=None):
        """
        Generate realistic rainfall reading
        
        SENSOR: Rain Gauge (Tipping Bucket)
        RANGE: 0-200 mm/hour
        ACCURACY: ±2%
        
        PATTERNS:
        - Zero most of the time
        - Heavy during monsoon season
        - Occasional showers in other seasons
        - Higher probability in evening
        """
        hour = self._get_hour_of_day(current_time)
        seasonal = self._get_seasonal_factor(current_time)
        
        # Base probability of rain
        rain_probability = 0.05  # 5% base chance
        
        # Increase during monsoon
        rain_probability += seasonal['monsoon'] * 0.4  # Up to 45% in monsoon
        
        # Higher in afternoon/evening
        if 14 <= hour <= 20:
            rain_probability *= 1.5
        
        # Check if raining
        seed = self._get_time_seed(current_time)
        random.seed(seed)
        
        if random.random() < rain_probability:
            # Light to heavy rain
            if seasonal['monsoon'] > 0.5:
                # Monsoon: heavier rain
                rainfall = random.uniform(5, 25)
            else:
                # Other seasons: light rain
                rainfall = random.uniform(0.5, 8)
        else:
            rainfall = 0
        
        return round(rainfall, 1)
    
    def generate_soil_npk(self, current_time=None):
        """
        Generate realistic NPK soil nutrient readings
        
        SENSOR: NPK Soil Sensor (RS485)
        RANGE: 0-200 ppm each (N, P, K)
        ACCURACY: ±5%
        
        PATTERNS:
        - Depletes slowly over time (crop uptake)
        - Increases with fertilizer application
        - Nitrogen more volatile (leaching in rain)
        """
        seed = self._get_time_seed(current_time)
        random.seed(seed)
        
        # Base levels (well-fertilized field)
        base_n = 65
        base_p = 45
        base_k = 60
        
        # Simulate gradual depletion (within hour, minimal)
        minute = datetime.now().minute
        depletion = minute * 0.1  # Small hourly depletion
        
        # Random fertilizer events (10% chance)
        if random.random() < 0.1:
            fertilizer_boost = random.uniform(10, 25)
        else:
            fertilizer_boost = 0
        
        # Nitrogen leaching in rain
        seasonal = self._get_seasonal_factor(current_time)
        n_leaching = seasonal['monsoon'] * 8  # N loss in monsoon
        
        nitrogen = base_n - depletion - n_leaching + fertilizer_boost
        phosphorus = base_p - (depletion * 0.5) + fertilizer_boost
        potassium = base_k - (depletion * 0.7) + fertilizer_boost
        
        # Add sensor noise
        nitrogen = self._add_sensor_noise(nitrogen, noise_percent=5)
        phosphorus = self._add_sensor_noise(phosphorus, noise_percent=5)
        potassium = self._add_sensor_noise(potassium, noise_percent=5)
        
        return {
            'nitrogen': round(max(20, min(100, nitrogen)), 1),
            'phosphorus': round(max(15, min(80, phosphorus)), 1),
            'potassium': round(max(20, min(100, potassium)), 1)
        }
    
    def generate_complete_reading(self, current_time=None):
        """
        Generate all sensor readings at once
        
        Returns: dict with all sensor values and metadata
        """
        if current_time is None:
            current_time = datetime.now()
        
        temperature = self.generate_temperature(current_time)
        humidity = self.generate_humidity(current_time)
        soil_moisture = self.generate_soil_moisture(current_time)
        light = self.generate_light_intensity(current_time)
        ph = self.generate_soil_ph(current_time)
        rain = self.generate_rainfall(current_time)
        npk = self.generate_soil_npk(current_time)
        
        return {
            'sensor_id': self.sensor_id,
            'timestamp': current_time.strftime('%Y-%m-%d %H:%M:%S'),
            'location': self.location,
            
            # Environmental sensors
            'temperature': temperature,
            'humidity': humidity,
            'light_intensity': light,
            'rainfall': rain,
            
            # Soil sensors
            'soil_moisture': soil_moisture,
            'soil_ph': ph,
            'soil_npk_n': npk['nitrogen'],
            'soil_npk_p': npk['phosphorus'],
            'soil_npk_k': npk['potassium'],
            
            # Derived metrics
            'heat_index': self._calculate_heat_index(temperature, humidity),
            'vpd': self._calculate_vpd(temperature, humidity),
        }
    
    def _calculate_heat_index(self, temp, humidity):
        """
        Calculate heat index (feels-like temperature)
        
        ACADEMIC NOTE: NOAA Heat Index Formula
        Important for crop stress assessment
        """
        if temp < 27:
            return round(temp, 1)
        
        # Simplified heat index formula
        hi = (
            -8.78469475556 +
            1.61139411 * temp +
            2.33854883889 * humidity +
            -0.14611605 * temp * humidity +
            -0.012308094 * (temp ** 2) +
            -0.0164248277778 * (humidity ** 2) +
            0.002211732 * (temp ** 2) * humidity +
            0.00072546 * temp * (humidity ** 2) +
            -0.000003582 * (temp ** 2) * (humidity ** 2)
        )
        
        return round(hi, 1)
    
    def _calculate_vpd(self, temp, humidity):
        """
        Calculate Vapor Pressure Deficit
        
        ACADEMIC NOTE: VPD = SVP * (1 - RH/100)
        Critical for plant transpiration and growth
        Optimal VPD: 0.8-1.2 kPa
        """
        # Saturated Vapor Pressure (SVP) using Antoine equation
        svp = 0.611 * math.exp((17.27 * temp) / (temp + 237.3))
        
        # VPD
        vpd = svp * (1 - humidity / 100)
        
        return round(vpd, 2)
    
    def check_sensor_status(self, reading):
        """
        Evaluate sensor readings against optimal ranges
        
        Returns: (status, recommendations)
        """
        issues = []
        recommendations = []
        
        # Check each parameter
        temp = reading['temperature']
        if temp < self.optimal_ranges['temperature'][0]:
            issues.append('Temperature below optimal')
            recommendations.append('Consider greenhouse heating')
        elif temp > self.optimal_ranges['temperature'][1]:
            issues.append('Temperature above optimal')
            recommendations.append('Increase ventilation or use shade nets')
        
        humidity = reading['humidity']
        if humidity < self.optimal_ranges['humidity'][0]:
            issues.append('Humidity too low')
            recommendations.append('Increase irrigation frequency')
        elif humidity > self.optimal_ranges['humidity'][1]:
            issues.append('Humidity too high')
            recommendations.append('Improve ventilation, risk of fungal diseases')
        
        moisture = reading['soil_moisture']
        if moisture < self.optimal_ranges['soil_moisture'][0]:
            issues.append('Soil moisture low')
            recommendations.append('Irrigate immediately')
        elif moisture > self.optimal_ranges['soil_moisture'][1]:
            issues.append('Soil moisture high')
            recommendations.append('Check drainage, reduce irrigation')
        
        ph = reading['soil_ph']
        if ph < self.optimal_ranges['soil_ph'][0]:
            issues.append('Soil too acidic')
            recommendations.append('Apply lime to raise pH')
        elif ph > self.optimal_ranges['soil_ph'][1]:
            issues.append('Soil too alkaline')
            recommendations.append('Apply sulfur to lower pH')
        
        # Overall status
        if len(issues) == 0:
            status = 'OPTIMAL'
        elif len(issues) <= 2:
            status = 'WARNING'
        else:
            status = 'CRITICAL'
        
        return {
            'status': status,
            'issues': issues,
            'recommendations': recommendations,
            'issue_count': len(issues)
        }

# =============================================================================
# GLOBAL INSTANCE
# =============================================================================

# Create singleton instance
virtual_sensor = VirtualSensorSimulator()

# =============================================================================
# USAGE EXAMPLES:
# 
# from utils.virtual_sensor_simulator import virtual_sensor
# 
# # Get current reading
# reading = virtual_sensor.generate_complete_reading()
# print(f"Temperature: {reading['temperature']}°C")
# print(f"Humidity: {reading['humidity']}%")
# print(f"Soil Moisture: {reading['soil_moisture']}%")
# 
# # Check status
# status = virtual_sensor.check_sensor_status(reading)
# print(f"Status: {status['status']}")
# print(f"Issues: {status['issues']}")
# print(f"Recommendations: {status['recommendations']}")
# 
# # Generate historical data
# historical = []
# for i in range(24):
#     past_time = datetime.now() - timedelta(hours=i)
#     reading = virtual_sensor.generate_complete_reading(past_time)
#     historical.append(reading)
# 
# =============================================================================
