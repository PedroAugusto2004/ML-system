@echo off
echo 🚀 Starting ML Model Deployment...

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js not found. Please install Node.js first.
    pause
    exit /b 1
)

REM Check if serverless is installed
serverless --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 📦 Installing Serverless Framework...
    npm install -g serverless
)

REM Install dependencies
if not exist node_modules (
    echo 📦 Installing Node.js dependencies...
    npm install
)

REM Train the model
echo 🤖 Training ML model...
python train.py

REM Check if models directory exists
if not exist models (
    echo ❌ Models directory not found. Please run train.py first.
    pause
    exit /b 1
)

REM Deploy to AWS
echo ☁️ Deploying to AWS Lambda...
serverless deploy

echo ✅ Deployment completed!
echo.
echo 📋 Getting API endpoints...
serverless info

echo.
echo 🧪 Test your API with:
echo python test_api.py YOUR_API_GATEWAY_URL
pause