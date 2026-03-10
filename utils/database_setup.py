"""
Database Setup and Management for Smart Agriculture System
Handles SQLite database operations for sensor data, logs, and alerts
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import os

class AgricultureDatabase:
    """Manages SQLite database for agriculture system"""
    
    def __init__(self, db_path='database/agriculture.db'):
        self.db_path = db_path
        self._ensure_directory_exists()
        self.conn = None
        self.cursor = None
        self._initialize_database()
    
    def _ensure_directory_exists(self):
        """Create database directory if it doesn't exist"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        return self.conn
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def _initialize_database(self):
        """Create all necessary tables"""
        self.connect()
        
        # Sensor readings table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                sensor_id TEXT NOT NULL,
                temperature REAL,
                humidity REAL,
                soil_moisture REAL,
                light_intensity REAL,
                soil_ph REAL,
                rainfall REAL
            )
        ''')
        
        # Irrigation logs table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS irrigation_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                action TEXT NOT NULL,
                duration_minutes INTEGER,
                water_used_liters REAL,
                trigger_type TEXT,
                notes TEXT
            )
        ''')
        
        # Alerts table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT NOT NULL,
                sensor_name TEXT,
                value REAL,
                message TEXT,
                severity TEXT,
                acknowledged INTEGER DEFAULT 0
            )
        ''')
        
        # ML predictions log
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                model_name TEXT NOT NULL,
                prediction_type TEXT,
                input_features TEXT,
                prediction_result TEXT,
                confidence REAL
            )
        ''')
        
        # Crop recommendations history
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS crop_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                recommended_crop TEXT,
                soil_type TEXT,
                season TEXT,
                confidence_score REAL,
                reasons TEXT
            )
        ''')
        
        # System settings
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_name TEXT UNIQUE NOT NULL,
                setting_value TEXT,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # User queries (for chatbot)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                query_text TEXT,
                response_text TEXT,
                query_category TEXT
            )
        ''')
        
        self.conn.commit()
        self.close()
    
    def insert_sensor_reading(self, reading_data):
        """Insert a new sensor reading"""
        self.connect()
        try:
            self.cursor.execute('''
                INSERT INTO sensor_readings 
                (timestamp, sensor_id, temperature, humidity, soil_moisture, 
                 light_intensity, soil_ph, rainfall)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                reading_data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                reading_data.get('sensor_id', 'UNKNOWN'),
                reading_data.get('temperature'),
                reading_data.get('humidity'),
                reading_data.get('soil_moisture'),
                reading_data.get('light_intensity'),
                reading_data.get('soil_ph'),
                reading_data.get('rainfall')
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting sensor reading: {e}")
            return False
        finally:
            self.close()
    
    def get_latest_readings(self, limit=10):
        """Get latest sensor readings"""
        self.connect()
        query = f'''
            SELECT * FROM sensor_readings 
            ORDER BY timestamp DESC 
            LIMIT {limit}
        '''
        df = pd.read_sql_query(query, self.conn)
        self.close()
        return df
    
    def get_readings_by_date_range(self, start_date, end_date):
        """Get sensor readings within date range"""
        self.connect()
        query = '''
            SELECT * FROM sensor_readings 
            WHERE DATE(timestamp) BETWEEN ? AND ?
            ORDER BY timestamp DESC
        '''
        df = pd.read_sql_query(query, self.conn, params=(start_date, end_date))
        self.close()
        return df
    
    def insert_alert(self, alert_data):
        """Insert a new alert"""
        self.connect()
        try:
            self.cursor.execute('''
                INSERT INTO alerts 
                (alert_type, sensor_name, value, message, severity)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                alert_data.get('alert_type'),
                alert_data.get('sensor_name'),
                alert_data.get('value'),
                alert_data.get('message'),
                alert_data.get('severity', 'WARNING')
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting alert: {e}")
            return False
        finally:
            self.close()
    
    def get_active_alerts(self):
        """Get unacknowledged alerts"""
        self.connect()
        query = '''
            SELECT * FROM alerts 
            WHERE acknowledged = 0
            ORDER BY timestamp DESC
        '''
        df = pd.read_sql_query(query, self.conn)
        self.close()
        return df
    
    def acknowledge_alert(self, alert_id):
        """Mark an alert as acknowledged"""
        self.connect()
        try:
            self.cursor.execute('''
                UPDATE alerts 
                SET acknowledged = 1 
                WHERE id = ?
            ''', (alert_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error acknowledging alert: {e}")
            return False
        finally:
            self.close()
    
    def log_irrigation_action(self, action_data):
        """Log irrigation pump action"""
        self.connect()
        try:
            self.cursor.execute('''
                INSERT INTO irrigation_logs 
                (action, duration_minutes, water_used_liters, trigger_type, notes)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                action_data.get('action'),
                action_data.get('duration_minutes'),
                action_data.get('water_used_liters'),
                action_data.get('trigger_type'),
                action_data.get('notes')
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error logging irrigation: {e}")
            return False
        finally:
            self.close()
    
    def get_irrigation_history(self, limit=50):
        """Get irrigation history"""
        self.connect()
        query = f'''
            SELECT * FROM irrigation_logs 
            ORDER BY timestamp DESC 
            LIMIT {limit}
        '''
        df = pd.read_sql_query(query, self.conn)
        self.close()
        return df
    
    def save_prediction(self, prediction_data):
        """Save ML model prediction"""
        self.connect()
        try:
            self.cursor.execute('''
                INSERT INTO predictions 
                (model_name, prediction_type, input_features, prediction_result, confidence)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                prediction_data.get('model_name'),
                prediction_data.get('prediction_type'),
                prediction_data.get('input_features'),
                prediction_data.get('prediction_result'),
                prediction_data.get('confidence')
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error saving prediction: {e}")
            return False
        finally:
            self.close()
    
    def get_statistics(self):
        """Get overall system statistics"""
        self.connect()
        stats = {}
        
        # Total readings
        self.cursor.execute('SELECT COUNT(*) FROM sensor_readings')
        stats['total_readings'] = self.cursor.fetchone()[0]
        
        # Active alerts
        self.cursor.execute('SELECT COUNT(*) FROM alerts WHERE acknowledged = 0')
        stats['active_alerts'] = self.cursor.fetchone()[0]
        
        # Total irrigation events
        self.cursor.execute('SELECT COUNT(*) FROM irrigation_logs')
        stats['irrigation_events'] = self.cursor.fetchone()[0]
        
        # Total water used
        self.cursor.execute('SELECT SUM(water_used_liters) FROM irrigation_logs')
        result = self.cursor.fetchone()[0]
        stats['total_water_used'] = result if result else 0
        
        self.close()
        return stats
    
    def clear_old_data(self, days_to_keep=90):
        """Clear data older than specified days"""
        self.connect()
        try:
            cutoff_date = (datetime.now() - timedelta(days=days_to_keep)).strftime('%Y-%m-%d')
            
            self.cursor.execute('''
                DELETE FROM sensor_readings 
                WHERE DATE(timestamp) < ?
            ''', (cutoff_date,))
            
            self.cursor.execute('''
                DELETE FROM alerts 
                WHERE DATE(timestamp) < ? AND acknowledged = 1
            ''', (cutoff_date,))
            
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error clearing old data: {e}")
            return False
        finally:
            self.close()


def get_database():
    """Get database instance"""
    return AgricultureDatabase()


if __name__ == "__main__":
    print("Initializing Agriculture Database...")
    db = AgricultureDatabase()
    
    print("\n✅ Database initialized successfully!")
    print(f"   Location: {db.db_path}")
    
    # Test insert
    print("\n📝 Testing sensor reading insert...")
    test_reading = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'sensor_id': 'TEST_001',
        'temperature': 25.5,
        'humidity': 65.0,
        'soil_moisture': 70.0,
        'light_intensity': 45000.0,
        'soil_ph': 6.8,
        'rainfall': 0.0
    }
    
    if db.insert_sensor_reading(test_reading):
        print("   ✅ Test reading inserted successfully!")
    
    # Get statistics
    print("\n📊 Database Statistics:")
    stats = db.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
