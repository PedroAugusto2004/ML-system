#!/bin/bash

echo "🚀 Starting ML Model Deployment..."

# Check if serverless is installed
if ! command -v serverless &> /dev/null; then
    echo "❌ Serverless Framework not found. Installing..."
    npm install -g serverless
fi

# Check if serverless-python-requirements plugin is installed
if [ ! -d "node_modules/serverless-python-requirements" ]; then
    echo "📦 Installing serverless-python-requirements plugin..."
    npm install serverless-python-requirements
fi

# Train the model
echo "🤖 Training ML model..."
python train.py

# Check if models directory exists
if [ ! -d "models" ]; then
    echo "❌ Models directory not found. Please run train.py first."
    exit 1
fi

# Deploy to AWS
echo "☁️ Deploying to AWS Lambda..."
serverless deploy

echo "✅ Deployment completed!"
echo ""
echo "📋 API Endpoints:"
serverless info --verbose | grep -E "(POST|GET).*https"
echo ""
echo "🧪 Test your API:"
echo "curl -X POST https://YOUR_API_GATEWAY_URL/dev/predict \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"age\": 35, \"tenure\": 2.5, \"monthly_charges\": 75.0, \"contract_type\": \"Month-to-month\"}'"