"""
Flask API for Fraud Detection System
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import pandas as pd
from config import MODEL_PATH, SCALER_PATH, FEATURE_COLUMNS
from database import init_database, save_transaction, get_all_transactions, get_analytics
import os

app = Flask(__name__)
CORS(app)

# Initialize database
init_database()

# Load model and scaler
model = None
scaler = None

def load_model():
    """Load the trained model and scaler"""
    global model, scaler
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
    if os.path.exists(SCALER_PATH):
        scaler = joblib.load(SCALER_PATH)

load_model()

@app.route('/', methods=['GET'])
def index():
    """Root endpoint with API information"""
    return jsonify({
        'message': 'Credit Card Fraud Detection API',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'health': {
                'url': '/health',
                'method': 'GET',
                'description': 'Check API health and model status'
            },
            'predict': {
                'url': '/predict',
                'method': 'POST',
                'description': 'Predict if a transaction is fraudulent'
            },
            'predict_batch': {
                'url': '/predict/batch',
                'method': 'POST',
                'description': 'Predict multiple transactions'
            },
            'transactions': {
                'url': '/transactions',
                'method': 'GET',
                'description': 'Get all stored transactions'
            },
            'analytics': {
                'url': '/analytics',
                'method': 'GET',
                'description': 'Get analytics data'
            }
        },
        'model_status': {
            'model_loaded': model is not None,
            'scaler_loaded': scaler is not None
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'scaler_loaded': scaler is not None
    })

@app.route('/predict', methods=['POST'])
def predict():
    """Predict if a transaction is fraudulent"""
    try:
        if model is None or scaler is None:
            return jsonify({
                'error': 'Model not loaded. Please train the model first.'
            }), 500
        
        data = request.get_json() if request.is_json else request.get_json(force=True)
        
        # Validate input
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Extract features with validation
        features = []
        missing_features = []
        for col in FEATURE_COLUMNS:
            if col not in data:
                missing_features.append(col)
            else:
                try:
                    features.append(float(data[col]))
                except (ValueError, TypeError):
                    return jsonify({'error': f'Invalid value for feature {col}. Must be a number.'}), 400
        
        if missing_features:
            return jsonify({'error': f'Missing features: {", ".join(missing_features)}'}), 400
        
        # Validate feature count
        if len(features) != len(FEATURE_COLUMNS):
            return jsonify({'error': f'Expected {len(FEATURE_COLUMNS)} features, got {len(features)}'}), 400
        
        # Convert to numpy array and reshape
        features_array = np.array(features).reshape(1, -1)
        
        # Scale features
        features_scaled = scaler.transform(features_array)
        
        # Make prediction
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0]
        
        fraud_probability = float(probability[1])
        
        # Save to database (DISABLED)
        # try:
        #     transaction_id = save_transaction(data, int(prediction), fraud_probability)
        # except Exception as db_error:
        #     # Log error but don't fail the prediction
        #     print(f"Database error: {db_error}")
        #     transaction_id = None
        transaction_id = None
        
        return jsonify({
            'transaction_id': transaction_id,
            'prediction': int(prediction),
            'is_fraud': bool(prediction),
            'fraud_probability': fraud_probability,
            'non_fraud_probability': float(probability[0])
        })
    
    except ValueError as ve:
        return jsonify({'error': f'Invalid input: {str(ve)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Prediction error: {str(e)}'}), 500

@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """Predict multiple transactions from CSV"""
    try:
        if model is None or scaler is None:
            return jsonify({
                'error': 'Model not loaded. Please train the model first.'
            }), 500
        
        data = request.get_json()
        
        if 'transactions' not in data:
            return jsonify({'error': 'No transactions provided'}), 400
        
        transactions = data['transactions']
        results = []
        
        for transaction in transactions:
            # Extract features
            features = []
            for col in FEATURE_COLUMNS:
                if col not in transaction:
                    continue
                features.append(float(transaction[col]))
            
            if len(features) != len(FEATURE_COLUMNS):
                continue
            
            # Convert to numpy array and reshape
            features_array = np.array(features).reshape(1, -1)
            
            # Scale features
            features_scaled = scaler.transform(features_array)
            
            # Make prediction
            prediction = model.predict(features_scaled)[0]
            probability = model.predict_proba(features_scaled)[0]
            
            fraud_probability = float(probability[1])
            
            # Save to database (DISABLED)
            # transaction_id = save_transaction(transaction, int(prediction), fraud_probability)
            transaction_id = None
            
            results.append({
                'transaction_id': transaction_id,
                'prediction': int(prediction),
                'is_fraud': bool(prediction),
                'fraud_probability': fraud_probability
            })
        
        return jsonify({
            'total_processed': len(results),
            'results': results
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/transactions', methods=['GET'])
def get_transactions():
    """Get all stored transactions"""
    try:
        transactions = get_all_transactions()
        return jsonify({
            'total': len(transactions),
            'transactions': transactions
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analytics', methods=['GET'])
def analytics():
    """Get analytics data"""
    try:
        analytics_data = get_analytics()
        return jsonify(analytics_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
