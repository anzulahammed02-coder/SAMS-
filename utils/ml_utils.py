"""
Machine Learning Utilities for Smart Agriculture
Handles model training, prediction, and evaluation
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, mean_squared_error
import joblib
import os

class IrrigationPredictor:
    """Predicts whether irrigation is needed based on sensor data"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = ['temperature', 'humidity', 'soil_moisture', 'light_intensity', 'soil_ph']
        self.is_trained = False
    
    def train(self, data):
        """Train the irrigation prediction model"""
        if 'irrigation_needed' not in data.columns:
            # Create target variable if not exists
            data['irrigation_needed'] = ((data['soil_moisture'] < 60) & 
                                        (data['temperature'] > 28)).astype(int)
        
        X = data[self.feature_names]
        y = data['irrigation_needed']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        self.is_trained = True
        
        return {
            'accuracy': accuracy,
            'classification_report': classification_report(y_test, y_pred),
            'feature_importance': dict(zip(self.feature_names, self.model.feature_importances_))
        }
    
    def predict(self, sensor_data):
        """Predict if irrigation is needed"""
        if not self.is_trained or self.model is None:
            raise ValueError("Model not trained. Please train the model first.")
        
        # Prepare input
        if isinstance(sensor_data, dict):
            X = pd.DataFrame([sensor_data])[self.feature_names]
        else:
            X = sensor_data[self.feature_names]
        
        # Scale and predict
        X_scaled = self.scaler.transform(X)
        prediction = self.model.predict(X_scaled)[0]
        probability = self.model.predict_proba(X_scaled)[0]
        
        # Handle both binary and multi-class predictions
        if len(probability) >= 2:
            return {
                'irrigation_needed': bool(prediction),
                'confidence': float(max(probability)),
                'probability_no': float(probability[0]),
                'probability_yes': float(probability[1])
            }
        else:
            # Single class case
            return {
                'irrigation_needed': bool(prediction),
                'confidence': float(probability[0]),
                'probability_no': 1.0 - float(probability[0]),
                'probability_yes': float(probability[0])
            }
    
    def get_recommendation(self, sensor_data):
        """Get detailed irrigation recommendation"""
        prediction = self.predict(sensor_data)
        
        if prediction['irrigation_needed']:
            # Calculate recommended duration
            moisture_deficit = 80 - sensor_data['soil_moisture']
            duration = max(5, min(30, int(moisture_deficit * 0.5)))
            
            recommendation = {
                'action': 'IRRIGATE',
                'confidence': prediction['confidence'],
                'duration_minutes': duration,
                'reason': self._get_reason(sensor_data),
                'urgency': 'HIGH' if sensor_data['soil_moisture'] < 50 else 'MEDIUM'
            }
        else:
            recommendation = {
                'action': 'NO IRRIGATION NEEDED',
                'confidence': prediction['confidence'],
                'duration_minutes': 0,
                'reason': "Soil moisture and environmental conditions are optimal",
                'urgency': 'LOW'
            }
        
        return recommendation
    
    def _get_reason(self, sensor_data):
        """Generate explanation for prediction"""
        reasons = []
        
        if sensor_data['soil_moisture'] < 60:
            reasons.append(f"Soil moisture ({sensor_data['soil_moisture']:.1f}%) is below optimal")
        
        if sensor_data['temperature'] > 28:
            reasons.append(f"High temperature ({sensor_data['temperature']:.1f}°C) increases evaporation")
        
        if sensor_data['humidity'] < 50:
            reasons.append(f"Low humidity ({sensor_data['humidity']:.1f}%) increases water loss")
        
        return " | ".join(reasons) if reasons else "Preventive irrigation recommended"
    
    def save_model(self, filepath='models/irrigation_model.pkl'):
        """Save trained model"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names
        }, filepath)
    
    def load_model(self, filepath='models/irrigation_model.pkl'):
        """Load trained model"""
        if os.path.exists(filepath):
            data = joblib.load(filepath)
            self.model = data['model']
            self.scaler = data['scaler']
            self.feature_names = data['feature_names']
            self.is_trained = True
            return True
        return False


class CropRecommender:
    """Recommends suitable crops based on conditions"""
    
    def __init__(self):
        self.model = None
        self.label_encoder = LabelEncoder()
        self.scaler = StandardScaler()
        self.is_trained = False
        self.crop_info = {
            'Rice': {'temp_range': (20, 35), 'moisture_range': (70, 85)},
            'Wheat': {'temp_range': (15, 25), 'moisture_range': (50, 70)},
            'Maize': {'temp_range': (18, 30), 'moisture_range': (60, 75)},
            'Cotton': {'temp_range': (21, 35), 'moisture_range': (55, 70)},
            'Sugarcane': {'temp_range': (20, 35), 'moisture_range': (75, 90)},
            'Potato': {'temp_range': (15, 25), 'moisture_range': (65, 80)},
            'Tomato': {'temp_range': (20, 30), 'moisture_range': (60, 75)}
        }
    
    def create_training_data(self):
        """Create synthetic training data for crop recommendation"""
        data = []
        
        for crop, conditions in self.crop_info.items():
            for _ in range(100):
                temp = np.random.uniform(*conditions['temp_range'])
                moisture = np.random.uniform(*conditions['moisture_range'])
                humidity = np.random.uniform(40, 80)
                ph = np.random.uniform(5.5, 7.5)
                
                data.append({
                    'temperature': temp,
                    'soil_moisture': moisture,
                    'humidity': humidity,
                    'soil_ph': ph,
                    'crop': crop
                })
        
        return pd.DataFrame(data)
    
    def train(self, data=None):
        """Train crop recommendation model"""
        if data is None:
            data = self.create_training_data()
        
        features = ['temperature', 'soil_moisture', 'humidity', 'soil_ph']
        X = data[features]
        y = self.label_encoder.fit_transform(data['crop'])
        
        # Split and scale
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            random_state=42
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        self.is_trained = True
        
        return {'accuracy': accuracy}
    
    def recommend(self, sensor_data):
        """Recommend suitable crops"""
        if not self.is_trained:
            self.train()
        
        features = ['temperature', 'soil_moisture', 'humidity', 'soil_ph']
        X = pd.DataFrame([sensor_data])[features]
        X_scaled = self.scaler.transform(X)
        
        # Get predictions
        probabilities = self.model.predict_proba(X_scaled)[0]
        crops = self.label_encoder.classes_
        
        # Sort by probability
        crop_scores = sorted(
            zip(crops, probabilities),
            key=lambda x: x[1],
            reverse=True
        )
        
        recommendations = []
        for crop, score in crop_scores[:3]:
            recommendations.append({
                'crop': crop,
                'suitability_score': float(score),
                'conditions': self.crop_info.get(crop, {}),
                'reason': self._get_crop_reason(crop, sensor_data)
            })
        
        return recommendations
    
    def _get_crop_reason(self, crop, sensor_data):
        """Generate reason for crop recommendation"""
        if crop not in self.crop_info:
            return "Based on environmental conditions"
        
        conditions = self.crop_info[crop]
        temp_range = conditions['temp_range']
        moisture_range = conditions['moisture_range']
        
        reasons = []
        
        temp = sensor_data['temperature']
        if temp_range[0] <= temp <= temp_range[1]:
            reasons.append(f"Temperature ({temp:.1f}°C) is ideal")
        
        moisture = sensor_data['soil_moisture']
        if moisture_range[0] <= moisture <= moisture_range[1]:
            reasons.append(f"Soil moisture ({moisture:.1f}%) is suitable")
        
        return " | ".join(reasons) if reasons else "Good environmental match"
    
    def save_model(self, filepath='models/crop_recommendation.pkl'):
        """Save trained model"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'crop_info': self.crop_info
        }, filepath)
    
    def load_model(self, filepath='models/crop_recommendation.pkl'):
        """Load trained model"""
        if os.path.exists(filepath):
            data = joblib.load(filepath)
            self.model = data['model']
            self.scaler = data['scaler']
            self.label_encoder = data['label_encoder']
            self.crop_info = data['crop_info']
            self.is_trained = True
            return True
        return False


class WaterUsageOptimizer:
    """Optimizes water usage based on predictions"""
    
    @staticmethod
    def calculate_water_requirement(sensor_data, duration_minutes):
        """Calculate estimated water requirement"""
        # Base calculation: 5 liters per minute
        base_flow = 5.0
        
        # Adjust for soil moisture
        moisture_factor = 1.0
        if sensor_data['soil_moisture'] < 50:
            moisture_factor = 1.3
        elif sensor_data['soil_moisture'] < 60:
            moisture_factor = 1.1
        
        # Adjust for temperature
        temp_factor = 1.0
        if sensor_data['temperature'] > 30:
            temp_factor = 1.2
        elif sensor_data['temperature'] > 25:
            temp_factor = 1.1
        
        total_water = base_flow * duration_minutes * moisture_factor * temp_factor
        
        return round(total_water, 2)
    
    @staticmethod
    def optimize_schedule(sensor_data):
        """Suggest optimal irrigation schedule"""
        current_hour = pd.Timestamp.now().hour
        
        # Best times: early morning (5-7) or evening (17-19)
        if 5 <= current_hour <= 7:
            return "OPTIMAL TIME - Early morning (low evaporation)"
        elif 17 <= current_hour <= 19:
            return "OPTIMAL TIME - Evening (cooler temperature)"
        elif 10 <= current_hour <= 15:
            return "AVOID - Peak sun hours (high evaporation)"
        else:
            return "ACCEPTABLE - Consider waiting for optimal time"


if __name__ == "__main__":
    print("Testing ML Utilities...")
    
    # Test Irrigation Predictor
    print("\n🤖 Testing Irrigation Predictor...")
    from iot_simulator import generate_dataset
    
    data = generate_dataset(days=10)
    predictor = IrrigationPredictor()
    results = predictor.train(data)
    
    print(f"  ✅ Model trained with accuracy: {results['accuracy']:.2%}")
    print(f"  📊 Feature importance:")
    for feature, importance in results['feature_importance'].items():
        print(f"     {feature}: {importance:.3f}")
    
    # Test prediction
    test_data = {
        'temperature': 32,
        'humidity': 45,
        'soil_moisture': 55,
        'light_intensity': 65000,
        'soil_ph': 6.8
    }
    
    recommendation = predictor.get_recommendation(test_data)
    print(f"\n  🌱 Test Recommendation:")
    print(f"     Action: {recommendation['action']}")
    print(f"     Confidence: {recommendation['confidence']:.2%}")
    print(f"     Duration: {recommendation['duration_minutes']} minutes")
    
    # Test Crop Recommender
    print("\n🌾 Testing Crop Recommender...")
    recommender = CropRecommender()
    recommender.train()
    
    recommendations = recommender.recommend(test_data)
    print(f"  ✅ Top 3 crop recommendations:")
    for rec in recommendations:
        print(f"     {rec['crop']}: {rec['suitability_score']:.2%} - {rec['reason']}")
