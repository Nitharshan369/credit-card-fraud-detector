"""
Configuration file for Fraud Detection System
"""
import os

# Database Configuration
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'fraud_detection.db')

# Model Configuration
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'best_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'scaler.pkl')

# API Configuration
API_HOST = '0.0.0.0'
API_PORT = 5000
DEBUG = True

# Feature columns (V1-V28, Time, Amount)
FEATURE_COLUMNS = [f'V{i}' for i in range(1, 29)] + ['Time', 'Amount']
