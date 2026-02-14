@echo off
echo 🚀 Setting up Fraud Detection System...

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install Python dependencies
echo 📥 Installing Python dependencies...
pip install -r requirements.txt

REM Create models directory
echo 📁 Creating models directory...
if not exist models mkdir models

REM Check if dataset exists
if not exist creditcard.csv (
    echo ⚠️  Warning: creditcard.csv not found!
    echo Please download it from: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
    echo Place it in the project root directory.
) else (
    echo ✅ Dataset found!
)

REM Install frontend dependencies
echo 📦 Installing frontend dependencies...
cd frontend
call npm install
cd ..

echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Train the model: python train_model.py
echo 2. Start backend: python app.py
echo 3. Start frontend: cd frontend ^&^& npm start

pause
