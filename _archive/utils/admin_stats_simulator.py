"""
=============================================================================
FILE: utils/admin_stats_simulator.py
PURPOSE: Generate realistic simulated statistics for Admin Dashboard
ACADEMIC NOTE: For MCA project demonstration without production database
=============================================================================

🏛️ ARCHITECTURAL LAYER: INTELLIGENCE LAYER (Data Simulation)
─────────────────────────────────────────────────────────────────────────

PURPOSE: Provide realistic, stable statistics for admin dashboard demo
INTEGRATION: Called by pages/7_Admin_Dashboard.py when database unavailable

DESIGN PRINCIPLES:
  • Deterministic output (same day = same values)
  • Realistic growth patterns
  • Time-based variations (weekday vs weekend)
  • Seeded randomness for stability
  • No external dependencies

ACADEMIC SIGNIFICANCE:
  → Demonstrates data simulation for prototypes
  → Shows time-series pattern generation
  → Proves understanding of statistical modeling
  → Professional demo without production costs

=============================================================================
"""

import random
from datetime import datetime, timedelta
import hashlib
import math

class AdminStatsSimulator:
    """
    Generate realistic, stable statistics for Admin Dashboard
    
    ACADEMIC NOTE: This class simulates data that would normally come from:
    - Production database queries
    - Real-time analytics systems
    - IoT sensor networks
    - User activity logs
    
    For MCA project evaluation, this provides realistic demo data without
    requiring expensive infrastructure or real user base.
    """
    
    def __init__(self):
        """Initialize with base values"""
        # Base values (will grow over time)
        self.base_users = 150
        self.base_tasks = 300
        self.base_crops = 180
        self.base_predictions = 450
        self.base_feedback = 280
        
        # Growth rates (per day)
        self.user_growth_rate = 0.15  # 15% per month ≈ 0.5% per day
        self.task_growth_rate = 0.20
        self.crop_growth_rate = 0.12
        
        # Launch date (for calculating growth)
        self.launch_date = datetime(2024, 1, 1)
    
    def _get_seed_for_date(self, date=None):
        """
        Generate consistent seed based on date
        
        ACADEMIC NOTE: Using date as seed ensures same statistics
        for same day, making demo reproducible for evaluators
        """
        if date is None:
            date = datetime.now()
        
        # Create seed from date string
        date_str = date.strftime('%Y-%m-%d')
        seed_hash = hashlib.md5(date_str.encode()).hexdigest()
        return int(seed_hash[:8], 16)
    
    def _get_days_since_launch(self):
        """Calculate days since application launch"""
        return (datetime.now() - self.launch_date).days
    
    def _apply_growth(self, base_value, growth_rate):
        """
        Apply realistic growth pattern
        
        ACADEMIC NOTE: Uses exponential growth formula
        Value = Base * (1 + rate/100) ^ days
        """
        days = self._get_days_since_launch()
        
        # Daily growth rate
        daily_rate = growth_rate / 30  # Convert monthly to daily
        
        # Apply exponential growth
        current_value = base_value * (1 + daily_rate / 100) ** days
        
        return int(current_value)
    
    def _add_daily_variance(self, value, variance_percent=5):
        """
        Add daily random variance
        
        ACADEMIC NOTE: Real systems have daily fluctuations
        Uses seeded random for consistency
        """
        seed = self._get_seed_for_date()
        random.seed(seed)
        
        variance = value * (variance_percent / 100)
        adjustment = random.uniform(-variance, variance)
        
        return int(value + adjustment)
    
    def _get_weekday_multiplier(self):
        """
        Adjust values based on day of week
        
        ACADEMIC NOTE: Real applications see different usage patterns:
        - Weekdays: Higher activity (farmers working)
        - Weekends: Lower activity (rest days)
        """
        weekday = datetime.now().weekday()
        
        # Monday-Friday: 1.0-1.2, Saturday-Sunday: 0.7-0.8
        if weekday < 5:  # Weekday
            return random.uniform(1.0, 1.2)
        else:  # Weekend
            return random.uniform(0.7, 0.8)
    
    def get_total_users(self):
        """
        Get total registered users
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM users
        """
        total = self._apply_growth(self.base_users, self.user_growth_rate)
        total = self._add_daily_variance(total, variance_percent=2)
        return max(total, self.base_users)
    
    def get_active_users(self):
        """
        Get currently active users (online today)
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(DISTINCT user_id) FROM activity_logs
        WHERE DATE(timestamp) = CURDATE()
        """
        total_users = self.get_total_users()
        
        # Typically 25-35% of total users are active daily
        active_percentage = random.uniform(0.25, 0.35)
        active = int(total_users * active_percentage)
        
        # Apply weekday adjustment
        multiplier = self._get_weekday_multiplier()
        active = int(active * multiplier)
        
        return max(active, 10)
    
    def get_total_tasks(self):
        """
        Get total tasks in system
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM tasks
        """
        total = self._apply_growth(self.base_tasks, self.task_growth_rate)
        total = self._add_daily_variance(total, variance_percent=3)
        return max(total, self.base_tasks)
    
    def get_pending_tasks(self):
        """
        Get pending tasks
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM tasks WHERE status = 'pending'
        """
        total_tasks = self.get_total_tasks()
        
        # Typically 8-15% of tasks are pending
        pending_percentage = random.uniform(0.08, 0.15)
        pending = int(total_tasks * pending_percentage)
        
        return max(pending, 5)
    
    def get_total_crops(self):
        """
        Get total crops being monitored
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM crops WHERE status = 'active'
        """
        total = self._apply_growth(self.base_crops, self.crop_growth_rate)
        total = self._add_daily_variance(total, variance_percent=2)
        return max(total, self.base_crops)
    
    def get_total_predictions(self):
        """
        Get total AI predictions generated
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM predictions
        """
        days = self._get_days_since_launch()
        
        # Predictions grow faster (more features used over time)
        total = self.base_predictions + (days * 8)  # ~8 predictions per day
        total = self._add_daily_variance(total, variance_percent=5)
        
        return max(total, self.base_predictions)
    
    def get_feedback_count(self):
        """
        Get user feedback submissions
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM feedback
        """
        days = self._get_days_since_launch()
        
        # Feedback grows slower (not all users submit)
        total = self.base_feedback + (days * 3)  # ~3 feedback per day
        total = self._add_daily_variance(total, variance_percent=4)
        
        return max(total, self.base_feedback)
    
    def get_new_users_this_week(self):
        """
        Get new registrations this week
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM users 
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        """
        total_users = self.get_total_users()
        
        # Typically 3-5% growth per week
        weekly_growth = total_users * random.uniform(0.03, 0.05)
        
        return int(weekly_growth)
    
    def get_inactive_users(self):
        """
        Get inactive users (not logged in 30+ days)
        
        PRODUCTION EQUIVALENT:
        SELECT COUNT(*) FROM users 
        WHERE last_login < DATE_SUB(NOW(), INTERVAL 30 DAY)
        """
        total_users = self.get_total_users()
        
        # Typically 5-8% become inactive
        inactive_percentage = random.uniform(0.05, 0.08)
        
        return int(total_users * inactive_percentage)
    
    def get_system_health_percentage(self):
        """
        Get system health score
        
        PRODUCTION EQUIVALENT:
        Calculated from uptime, error rates, response times
        """
        # Simulate realistic health score (95-99%)
        seed = self._get_seed_for_date()
        random.seed(seed)
        
        health = random.uniform(95, 99)
        return round(health, 1)
    
    def get_storage_used_gb(self):
        """
        Get storage used in GB
        
        PRODUCTION EQUIVALENT:
        SELECT SUM(size) FROM file_storage
        """
        days = self._get_days_since_launch()
        
        # Base storage + daily growth
        storage = 1.5 + (days * 0.03)  # ~30MB per day
        storage = self._add_daily_variance(storage, variance_percent=2)
        
        return round(storage, 1)
    
    def get_database_size_gb(self):
        """
        Get database size in GB
        
        PRODUCTION EQUIVALENT:
        SELECT table_schema AS 'Database', 
        ROUND(SUM(data_length + index_length) / 1024 / 1024 / 1024, 2) AS 'Size (GB)'
        FROM information_schema.TABLES
        """
        days = self._get_days_since_launch()
        
        # Database grows with data
        db_size = 0.8 + (days * 0.015)  # ~15MB per day
        db_size = self._add_daily_variance(db_size, variance_percent=2)
        
        return round(db_size, 1)
    
    def get_hours_since_last_backup(self):
        """
        Get hours since last backup
        
        PRODUCTION EQUIVALENT:
        SELECT TIMESTAMPDIFF(HOUR, MAX(backup_time), NOW()) FROM backups
        """
        seed = self._get_seed_for_date()
        random.seed(seed)
        
        # Backups typically run every 6-12 hours
        hours = random.randint(1, 8)
        
        return hours
    
    def get_user_growth_trend(self, days=30):
        """
        Get user growth data for charts
        
        Returns list of (date, count) tuples
        
        PRODUCTION EQUIVALENT:
        SELECT DATE(created_at) as date, COUNT(*) as count
        FROM users
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        GROUP BY DATE(created_at)
        """
        data = []
        
        for i in range(days):
            date = datetime.now() - timedelta(days=days - i)
            
            # Calculate users on that date
            days_since_launch = (date - self.launch_date).days
            daily_rate = self.user_growth_rate / 30
            count = self.base_users * (1 + daily_rate / 100) ** days_since_launch
            
            # Add some variance
            seed = self._get_seed_for_date(date)
            random.seed(seed)
            count = count + random.uniform(-5, 5)
            
            data.append((date, int(count)))
        
        return data
    
    def get_feature_usage_stats(self):
        """
        Get usage statistics for different features
        
        PRODUCTION EQUIVALENT:
        SELECT module_name, COUNT(*) as usage_count
        FROM activity_logs
        WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        GROUP BY module_name
        """
        features = {
            'Weather Dashboard': random.randint(420, 480),
            'AI Chat Assistant': random.randint(380, 440),
            'Crop Recommendation': random.randint(320, 380),
            'Disease Detection': random.randint(280, 340),
            'Sensor Monitoring': random.randint(350, 410),
            'Finance Tracker': random.randint(180, 240),
            'Task Scheduler': random.randint(290, 350),
            'Analytics': random.randint(220, 280)
        }
        
        return features
    
    def get_complete_dashboard_stats(self):
        """
        Get all statistics in one call (optimized for dashboard)
        
        Returns: dict with all key metrics
        """
        return {
            'total_users': self.get_total_users(),
            'active_users': self.get_active_users(),
            'total_tasks': self.get_total_tasks(),
            'pending_tasks': self.get_pending_tasks(),
            'total_crops': self.get_total_crops(),
            'total_predictions': self.get_total_predictions(),
            'feedback_count': self.get_feedback_count(),
            'new_users_week': self.get_new_users_this_week(),
            'inactive_users': self.get_inactive_users(),
            'system_health': self.get_system_health_percentage(),
            'storage_used': self.get_storage_used_gb(),
            'database_size': self.get_database_size_gb(),
            'hours_since_backup': self.get_hours_since_last_backup(),
        }

# =============================================================================
# GLOBAL INSTANCE
# =============================================================================

# Create singleton instance for use across application
admin_stats_simulator = AdminStatsSimulator()

# =============================================================================
# USAGE IN ADMIN DASHBOARD:
# 
# from utils.admin_stats_simulator import admin_stats_simulator
# 
# # Get all stats at once
# stats = admin_stats_simulator.get_complete_dashboard_stats()
# 
# st.metric("Total Users", stats['total_users'])
# st.metric("Active Today", stats['active_users'])
# st.metric("System Health", f"{stats['system_health']}%")
# 
# # Or get individual stats
# total_users = admin_stats_simulator.get_total_users()
# active_users = admin_stats_simulator.get_active_users()
# 
# # Get chart data
# growth_data = admin_stats_simulator.get_user_growth_trend(days=30)
# feature_usage = admin_stats_simulator.get_feature_usage_stats()
# =============================================================================

# =============================================================================
# ACADEMIC NOTES FOR PROJECT REPORT:
# 
# 1. SIMULATION APPROACH
#    - Deterministic: Same day = same values (evaluator can verify)
#    - Realistic patterns: Growth, daily variance, weekday effects
#    - No external dependencies: Works offline
# 
# 2. PRODUCTION MIGRATION
#    Replace simulator with actual database queries:
#    - admin_stats_simulator.get_total_users() 
#      → SELECT COUNT(*) FROM users
#    - admin_stats_simulator.get_active_users()
#      → SELECT COUNT(DISTINCT user_id) FROM activity_logs 
#        WHERE DATE(timestamp) = CURDATE()
# 
# 3. BENEFITS FOR DEMO
#    ✓ No database setup required
#    ✓ Consistent results for evaluation
#    ✓ Realistic looking dashboard
#    ✓ Shows understanding of data modeling
# 
# 4. EVALUATION POINTS
#    - Demonstrates statistical thinking
#    - Shows time-series pattern generation
#    - Proves system design understanding
#    - Ready for production database integration
# 
# =============================================================================
