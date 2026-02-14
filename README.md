# 🔒 Credit Card Fraud Detection System

A comprehensive machine learning-based fraud detection system with real-time prediction capabilities, analytics dashboard, and transaction storage.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Flask](https://img.shields.io/badge/Flask-API-green)
![React](https://img.shields.io/badge/React-18-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🎯 Project Overview

This system detects fraudulent credit card transactions using machine learning models. It provides:
- **Real-time fraud prediction** via REST API
- **Interactive dashboard** for visualization and analytics
- **Transaction storage** with SQLite database
- **Batch processing** for CSV file uploads
- **Model comparison** (Logistic Regression, Random Forest, XGBoost)

## 🏗️ Architecture

```
User → React UI → Flask API → ML Model
                           ↓
                        SQLite DB
```

### Tech Stack

**Backend:**
- Flask (REST API)
- scikit-learn (ML models)
- XGBoost (Gradient boosting)
- SQLite (Database)
- imbalanced-learn (SMOTE)

**Frontend:**
- React 18
- Recharts (Visualization)
- Axios (API calls)
- PapaParse (CSV parsing)

**ML Models:**
- Logistic Regression
- Random Forest
- XGBoost

## 📊 Dataset

The system uses the [Kaggle Credit Card Fraud Detection Dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud).

**Dataset Characteristics:**
- 284,807 transactions
- 30 features (V1-V28 are PCA transformed, Time, Amount)
- Highly imbalanced (~0.17% fraud cases)
- No missing values

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### ⚡ One-Command Setup (Optional)

If you prefer automated setup:

**Windows:**
```bash
setup.bat

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh


### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Card Fraudulent Detector"
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download the dataset**
   - Download `creditcard.csv` from [Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)
   - Place it in the project root directory

4. **Train the model**
   ```bash
   python train_model.py
   ```
   This will:
   - Load and preprocess the data
   - Apply SMOTE for class balancing
   - Train Logistic Regression, Random Forest, and XGBoost
   - Compare models and save the best one
   - Save the scaler for preprocessing

5. **Start the Flask backend**
   ```bash
   python app.py
   ```
   The API will be available at `http://localhost:5000`

6. **Install frontend dependencies**
   ```bash
   cd frontend
   npm install
   ```

7. **Start the React frontend**
   ```bash
   npm start
   ```
   The dashboard will open at `http://localhost:3000`

## 📁 Project Structure

```
Card Fraudulent Detector/
├── app.py                 # Flask API server
├── train_model.py         # Model training script
├── database.py            # Database operations
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── creditcard.csv         # Dataset (not included)
├── phase1_eda.ipynb      # Exploratory Data Analysis
├── models/                # Saved models (generated)
│   ├── best_model.pkl
│   └── scaler.pkl
├── fraud_detection.db     # SQLite database (generated)
└── frontend/              # React application
    ├── public/
    ├── src/
    │   ├── App.js        # Main React component
    │   ├── index.js
    │   └── index.css
    └── package.json
```

## 🔌 API Endpoints

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "scaler_loaded": true
}
```

### `POST /predict`
Predict if a single transaction is fraudulent.

**Request Body:**
```json
{
  "V1": -1.3598,
  "V2": -0.0728,
  ...
  "V28": -0.0211,
  "Time": 0,
  "Amount": 149.62
}
```

**Response:**
```json
{
  "transaction_id": 1,
  "prediction": 0,
  "is_fraud": false,
  "fraud_probability": 0.0012,
  "non_fraud_probability": 0.9988
}
```

### `POST /predict/batch`
Predict multiple transactions from CSV.

**Request Body:**
```json
{
  "transactions": [
    {"V1": -1.3598, "V2": -0.0728, ...},
    {"V1": 1.1918, "V2": 0.2661, ...}
  ]
}
```

### `GET /transactions`
Get all stored transactions.

**Response:**
```json
{
  "total": 100,
  "transactions": [...]
}
```

### `GET /analytics`
Get analytics data.

**Response:**
```json
{
  "total_transactions": 100,
  "fraud_count": 5,
  "non_fraud_count": 95,
  "fraud_rate": 5.0,
  "recent_fraud": 2
}
```

## 📈 Model Performance

The system trains and compares three models:

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
|-------|----------|-----------|--------|----------|--------|
| Logistic Regression | ~0.98 | ~0.85 | ~0.75 | ~0.80 | ~0.95 |
| Random Forest | ~0.99 | ~0.90 | ~0.80 | ~0.85 | ~0.97 |
| XGBoost | ~0.99 | ~0.92 | ~0.82 | ~0.87 | ~0.98 |

*Note: Actual metrics depend on the dataset and may vary.*

The best model (typically XGBoost) is automatically selected and saved.

## 🎨 Features

### Dashboard Features
- ✅ Real-time fraud prediction
- ✅ Interactive analytics dashboard
- ✅ Transaction history
- ✅ CSV batch upload
- ✅ Probability visualization
- ✅ Fraud vs Non-Fraud charts
- ✅ Statistics cards

### Backend Features
- ✅ RESTful API
- ✅ Automatic transaction storage
- ✅ Model persistence
- ✅ Error handling
- ✅ CORS enabled
- ✅ Batch processing

## 🧪 Testing

### Test Single Prediction
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "V1": -1.3598,
    "V2": -0.0728,
    "V3": 2.5363,
    ...
    "Amount": 149.62
  }'
```

### Test Health Check
```bash
curl http://localhost:5000/health
```

## 🚢 Deployment

### Backend Deployment (Render/Railway/Heroku)

1. **Create `Procfile`** (already included)
   ```
   web: gunicorn app:app
   ```

2. **Add gunicorn to requirements.txt**
   ```
   gunicorn==21.2.0
   ```

3. **Set environment variables**
   - `FLASK_ENV=production`
   - `API_HOST=0.0.0.0`
   - `API_PORT=5000`

### Frontend Deployment (Vercel/Netlify)

1. **Build the React app**
   ```bash
   cd frontend
   npm run build
   ```

2. **Set environment variable**
   - `REACT_APP_API_URL=https://your-backend-url.com`

3. **Deploy the `build` folder**

## 📝 Usage Examples

### Using the Dashboard

1. **Single Prediction:**
   - Fill in all 30 feature values (V1-V28, Time, Amount)
   - Click "🚀 Predict Fraud"
   - View the result with probability score

2. **Batch Prediction:**
   - Click "📁 Upload CSV file"
   - Select a CSV file with transaction data
   - View batch results

3. **Random Sample:**
   - Click "🎲 Generate Random Sample"
   - Automatically fills form with random values
   - Click "🚀 Predict Fraud"

### Using the API

```python
import requests
import json

# Single prediction
data = {
    "V1": -1.3598,
    "V2": -0.0728,
    # ... all 30 features
    "Amount": 149.62
}

response = requests.post('http://localhost:5000/predict', json=data)
result = response.json()
print(f"Fraud: {result['is_fraud']}, Probability: {result['fraud_probability']}")
```

## 🔧 Configuration

Edit `config.py` to customize:
- Database path
- Model paths
- API host and port
- Feature columns

## 📊 Exploratory Data Analysis

Run the Jupyter notebook `phase1_eda.ipynb` to:
- Analyze dataset statistics
- Visualize class distribution
- Check correlations
- Understand data imbalance

## 🐛 Troubleshooting

### Model not found error
- Run `python train_model.py` to train and save the model

### Database errors
- The database is created automatically on first run
- Check file permissions in the project directory

### CORS errors
- Ensure `flask-cors` is installed
- Check API URL in frontend `.env` file

### Port already in use
- Change port in `config.py` or `app.py`
- Update frontend API URL accordingly

## 🔮 Future Improvements

- [ ] Add authentication and user management
- [ ] Implement model retraining pipeline
- [ ] Add more visualization options
- [ ] Support for multiple models simultaneously
- [ ] Real-time streaming predictions
- [ ] Email/SMS alerts for fraud detection
- [ ] Model explainability (SHAP values)
- [ ] Docker containerization
- [ ] Unit and integration tests
- [ ] Performance monitoring

## 📄 License

This project is open source and available under the MIT License.

## 👥 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or issues, please open an issue on GitHub.

---

**Built with ❤️ for fraud detection and prevention**
