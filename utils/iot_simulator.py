"""
IoT Sensor Data Simulator
Generates realistic sensor readings for testing and development
"""

import random
import pandas as pd
from datetime import datetime, timedelta
import time

class IoTSensorSimulator:
    """Simulates various agricultural sensors"""
    
    def __init__(self):
        # Sensor ranges (min, max, optimal_range)
        self.sensor_configs = {
            'temperature': {'min': 15, 'max': 40, 'optimal': (20, 30), 'unit': '°C'},
            'humidity': {'min': 30, 'max': 95, 'optimal': (50, 70), 'unit': '%'},
            'soil_moisture': {'min': 20, 'max': 90, 'optimal': (60, 80), 'unit': '%'},
            'light_intensity': {'min': 0, 'max': 100000, 'optimal': (30000, 80000), 'unit': 'lux'},
            'soil_ph': {'min': 4.5, 'max': 8.5, 'optimal': (6.0, 7.5), 'unit': 'pH'},
            'rainfall': {'min': 0, 'max': 50, 'optimal': (0, 10), 'unit': 'mm'}
        }
        
        self.current_values = self._initialize_values()
    
    def _initialize_values(self):
        """Initialize sensor values within optimal ranges"""
        values = {}
        for sensor, config in self.sensor_configs.items():
            optimal_min, optimal_max = config['optimal']
            values[sensor] = random.uniform(optimal_min, optimal_max)
        return values
    
    def _add_noise(self, value, noise_factor=0.1):
        """Add realistic noise to sensor readings"""
        noise = random.uniform(-noise_factor, noise_factor) * value
        return value + noise
    
    def _simulate_daily_pattern(self, sensor_name, hour):
        """Simulate daily patterns for sensors"""
        if sensor_name == 'temperature':
            # Temperature peaks at 2 PM (14:00)
            base_temp = 25
            variation = 8 * (1 - abs(hour - 14) / 12)
            return base_temp + variation
        
        elif sensor_name == 'light_intensity':
            # Light intensity follows day/night cycle
            if 6 <= hour <= 18:
                peak = 80000
                return peak * (1 - abs(hour - 12) / 6)
            else:
                return random.uniform(0, 1000)
        
        elif sensor_name == 'humidity':
            # Humidity inversely related to temperature
            return 90 - (hour - 6) * 2 if 6 <= hour <= 18 else 70 + random.uniform(-10, 10)
        
        return None
    
    def generate_reading(self, add_daily_pattern=True):
        """Generate a single sensor reading"""
        current_hour = datetime.now().hour
        reading = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'sensor_id': f"SENSOR_{random.randint(1, 5):03d}"
        }
        
        for sensor, config in self.sensor_configs.items():
            if add_daily_pattern:
                pattern_value = self._simulate_daily_pattern(sensor, current_hour)
                if pattern_value:
                    value = pattern_value
                else:
                    value = self.current_values[sensor]
            else:
                value = self.current_values[sensor]
            
            value = self._add_noise(value)
            value = max(config['min'], min(config['max'], value))
            self.current_values[sensor] = value
            reading[sensor] = round(value, 2)
        
        return reading
    
    def generate_historical_data(self, days=30, readings_per_day=24):
        """Generate historical sensor data for training"""
        data = []
        start_date = datetime.now() - timedelta(days=days)
        
        for day in range(days):
            for hour in range(readings_per_day):
                timestamp = start_date + timedelta(days=day, hours=hour)
                
                reading = {
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'sensor_id': f"SENSOR_{random.randint(1, 5):03d}"
                }
                
                for sensor, config in self.sensor_configs.items():
                    pattern_value = self._simulate_daily_pattern(sensor, hour)
                    if pattern_value:
                        value = pattern_value + random.uniform(-5, 5)
                    else:
                        optimal_min, optimal_max = config['optimal']
                        value = random.uniform(optimal_min, optimal_max)
                    
                    value = max(config['min'], min(config['max'], value))
                    reading[sensor] = round(value, 2)
                
                # Add irrigation status
                if reading['soil_moisture'] < 60 and reading['temperature'] > 28:
                    reading['irrigation_needed'] = 1
                else:
                    reading['irrigation_needed'] = 0
                
                data.append(reading)
        
        return pd.DataFrame(data)
    
    def check_alert_conditions(self, reading):
        """Check if any sensor values require alerts"""
        alerts = []
        
        for sensor, value in reading.items():
            if sensor in ['timestamp', 'sensor_id']:
                continue
            
            if sensor in self.sensor_configs:
                config = self.sensor_configs[sensor]
                optimal_min, optimal_max = config['optimal']
                
                if value < optimal_min:
                    alerts.append({
                        'sensor': sensor,
                        'value': value,
                        'status': 'LOW',
                        'message': f'{sensor.replace("_", " ").title()} is below optimal range'
                    })
                elif value > optimal_max:
                    alerts.append({
                        'sensor': sensor,
                        'value': value,
                        'status': 'HIGH',
                        'message': f'{sensor.replace("_", " ").title()} is above optimal range'
                    })
        
        return alerts
    
    def get_sensor_status(self, reading):
        """Get overall sensor health status"""
        alerts = self.check_alert_conditions(reading)
        
        if len(alerts) == 0:
            return "OPTIMAL", "🟢"
        elif len(alerts) <= 2:
            return "WARNING", "🟡"
        else:
            return "CRITICAL", "🔴"


def get_live_reading():
    """Quick function to get a single live reading"""
    simulator = IoTSensorSimulator()
    return simulator.generate_reading()

def generate_dataset(days=30, readings_per_day=24):
    """Quick function to generate historical dataset"""
    simulator = IoTSensorSimulator()
    return simulator.generate_historical_data(days, readings_per_day)


if __name__ == "__main__":
    print("Testing IoT Sensor Simulator...")
    simulator = IoTSensorSimulator()
    
    print("\n📊 Single Reading:")
    reading = simulator.generate_reading()
    for key, value in reading.items():
        print(f"  {key}: {value}")
    
    print("\n🚨 Alert Check:")
    alerts = simulator.check_alert_conditions(reading)
    if alerts:
        for alert in alerts:
            print(f"  {alert['status']}: {alert['message']} (Value: {alert['value']})")
    else:
        print("  All sensors within optimal range ✅")
    
    print("\n📈 Generating Historical Data...")
    df = simulator.generate_historical_data(days=7, readings_per_day=24)
    print(f"  Generated {len(df)} records")
    print(f"  Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
