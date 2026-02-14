#!/bin/bash

echo "🚀 Setting up Fraud Detection System..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Create models directory
echo "📁 Creating models directory..."
mkdir -p models

# Check if dataset exists
if [ ! -f "creditcard.csv" ]; then
    echo "⚠️  Warning: creditcard.csv not found!"
    echo "Please download it from: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud"
    echo "Place it in the project root directory."
else
    echo "✅ Dataset found!"
fi

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Train the model: python train_model.py"
echo "2. Start backend: python app.py"
echo "3. Start frontend: cd frontend && npm start"
