"""
Database module for storing transactions
"""
import sqlite3
import json
from datetime import datetime
from config import DATABASE_PATH
import os

def init_database():
    """Initialize the database and create tables if they don't exist"""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_features TEXT NOT NULL,
            prediction INTEGER NOT NULL,
            probability REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()

def save_transaction(transaction_features, prediction, probability):
    """Save a transaction prediction to the database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    timestamp = datetime.now().isoformat()
    features_json = json.dumps(transaction_features)
    
    cursor.execute('''
        INSERT INTO transactions (transaction_features, prediction, probability, timestamp)
        VALUES (?, ?, ?, ?)
    ''', (features_json, int(prediction), float(probability), timestamp))
    
    conn.commit()
    transaction_id = cursor.lastrowid
    conn.close()
    
    return transaction_id

def get_all_transactions():
    """Retrieve all transactions from the database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, transaction_features, prediction, probability, timestamp
        FROM transactions
        ORDER BY timestamp DESC
    ''')
    
    transactions = cursor.fetchall()
    conn.close()
    
    return [
        {
            'id': row[0],
            'transaction_features': json.loads(row[1]),
            'prediction': row[2],
            'probability': row[3],
            'timestamp': row[4]
        }
        for row in transactions
    ]

def get_analytics():
    """Get analytics data from transactions"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Total transactions
    cursor.execute('SELECT COUNT(*) FROM transactions')
    total = cursor.fetchone()[0]
    
    # Fraud count
    cursor.execute('SELECT COUNT(*) FROM transactions WHERE prediction = 1')
    fraud_count = cursor.fetchone()[0]
    
    # Non-fraud count
    cursor.execute('SELECT COUNT(*) FROM transactions WHERE prediction = 0')
    non_fraud_count = cursor.fetchone()[0]
    
    # Recent fraud rate (last 24 hours)
    cursor.execute('''
        SELECT COUNT(*) FROM transactions 
        WHERE prediction = 1 
        AND timestamp >= datetime('now', '-1 day')
    ''')
    recent_fraud = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'total_transactions': total,
        'fraud_count': fraud_count,
        'non_fraud_count': non_fraud_count,
        'fraud_rate': (fraud_count / total * 100) if total > 0 else 0,
        'recent_fraud': recent_fraud
    }
