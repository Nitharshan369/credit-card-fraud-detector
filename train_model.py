"""
Model Training Script
Trains and compares Logistic Regression, Random Forest, and XGBoost models
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, 
    f1_score, roc_auc_score, classification_report, confusion_matrix
)
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import joblib
import os
from config import MODEL_PATH, SCALER_PATH, FEATURE_COLUMNS

def load_data():
    """Load the credit card fraud dataset"""
    print("Loading dataset...")
    df = pd.read_csv('creditcard.csv')
    return df

def preprocess_data(df):
    """Preprocess the data"""
    print("Preprocessing data...")
    
    # Separate features and target
    X = df[FEATURE_COLUMNS]
    y = df['Class']
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Apply SMOTE to handle class imbalance
    # Use a smaller sample for SMOTE to avoid memory issues
    print("Applying SMOTE to balance classes...")
    print("Note: Using a sample of the data for SMOTE to manage memory...")
    
    try:
        # Try SMOTE with a sample first
        np.random.seed(42)
        fraud_indices = np.where(y_train == 1)[0]
        non_fraud_indices = np.where(y_train == 0)[0]
        
        # Sample non-fraud cases (use 20% to reduce memory)
        sample_size = min(len(non_fraud_indices), 20000)
        sampled_non_fraud = np.random.choice(non_fraud_indices, size=sample_size, replace=False)
        
        # Combine fraud cases with sampled non-fraud
        balanced_indices = np.concatenate([fraud_indices, sampled_non_fraud])
        X_train_sample = X_train_scaled[balanced_indices]
        y_train_sample = y_train.iloc[balanced_indices].values
        
        # Apply SMOTE on the sample
        smote = SMOTE(random_state=42, sampling_strategy=0.3)  # Balance to 30% fraud
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train_sample, y_train_sample)
        
        print(f"Original training set shape: {X_train.shape}")
        print(f"Balanced training set shape: {X_train_balanced.shape}")
        print(f"Fraud cases in balanced set: {np.sum(y_train_balanced)}")
    except MemoryError:
        print("Memory error with SMOTE. Using class weights instead...")
        # Fallback: use original data with class weights in models
        X_train_balanced = X_train_scaled
        y_train_balanced = y_train.values
    
    return X_train_balanced, X_test_scaled, y_train_balanced, y_test, scaler

def train_models(X_train, X_test, y_train, y_test):
    """Train and compare multiple models"""
    models = {
        'Logistic Regression': LogisticRegression(
            max_iter=1000,
            random_state=42,
            n_jobs=-1
        ),
        'Random Forest': RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced'
        ),
        'XGBoost': xgb.XGBClassifier(
            random_state=42,
            n_jobs=-1,
            eval_metric='logloss'
        )
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\n{'='*50}")
        print(f"Training {name}...")
        print(f"{'='*50}")
        
        # Train model
        model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'roc_auc': roc_auc,
            'confusion_matrix': confusion_matrix(y_test, y_pred)
        }
        
        print(f"\n{name} Results:")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall: {recall:.4f}")
        print(f"F1-Score: {f1:.4f}")
        print(f"ROC-AUC: {roc_auc:.4f}")
        print(f"\nConfusion Matrix:")
        print(confusion_matrix(y_test, y_pred))
        print(f"\nClassification Report:")
        print(classification_report(y_test, y_pred))
    
    return results

def select_best_model(results):
    """Select the best model based on F1-score and ROC-AUC"""
    print(f"\n{'='*50}")
    print("Model Comparison Summary")
    print(f"{'='*50}")
    
    comparison_df = pd.DataFrame({
        name: {
            'Accuracy': result['accuracy'],
            'Precision': result['precision'],
            'Recall': result['recall'],
            'F1-Score': result['f1'],
            'ROC-AUC': result['roc_auc']
        }
        for name, result in results.items()
    }).T
    
    print(comparison_df)
    
    # Select best model based on F1-score (primary) and ROC-AUC (secondary)
    best_model_name = max(
        results.keys(),
        key=lambda x: (results[x]['f1'], results[x]['roc_auc'])
    )
    
    print(f"\n{'='*50}")
    print(f"Best Model: {best_model_name}")
    print(f"F1-Score: {results[best_model_name]['f1']:.4f}")
    print(f"ROC-AUC: {results[best_model_name]['roc_auc']:.4f}")
    print(f"{'='*50}")
    
    return best_model_name, results[best_model_name]['model']

def save_model(model, scaler):
    """Save the trained model and scaler"""
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    
    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Scaler saved to: {SCALER_PATH}")

def main():
    """Main training pipeline"""
    print("="*50)
    print("Fraud Detection Model Training")
    print("="*50)
    
    # Load data
    df = load_data()
    print(f"\nDataset shape: {df.shape}")
    print(f"Fraud cases: {df['Class'].sum()}")
    print(f"Non-fraud cases: {(df['Class'] == 0).sum()}")
    print(f"Fraud rate: {df['Class'].mean() * 100:.2f}%")
    
    # Preprocess
    X_train, X_test, y_train, y_test, scaler = preprocess_data(df)
    
    # Train models
    results = train_models(X_train, X_test, y_train, y_test)
    
    # Select best model
    best_model_name, best_model = select_best_model(results)
    
    # Save best model
    save_model(best_model, scaler)
    
    print("\nTraining completed successfully!")

if __name__ == '__main__':
    main()
