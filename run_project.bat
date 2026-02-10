@echo off
echo ==========================================
echo Integrated Business Analytics System
echo ==========================================

echo Step 1: Installing Dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error installing dependencies.
    pause
    exit /b
)

echo Step 2: Preparing Data...
python data_analysis.py
if %errorlevel% neq 0 (
    echo Error preparing data.
    pause
    exit /b
)

echo Step 3: Running Models (Clustering & Forecasting)...
python model.py
if %errorlevel% neq 0 (
    echo Error running models.
    pause
    exit /b
)

echo Step 4: Launching Dashboard...
streamlit run app.py

pause
