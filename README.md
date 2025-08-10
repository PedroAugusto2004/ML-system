# ML Model Deployment: Customer Churn Prediction API

A production-ready serverless ML API using AWS Lambda + API Gateway for customer churn prediction.

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Client App    │───▶│  API Gateway    │───▶│  Lambda Function│
│                 │    │                 │    │                 │
│ • Web App       │    │ • REST API      │    │ • ML Model      │
│ • Mobile App    │    │ • CORS Enabled  │    │ • Preprocessing │
│ • CLI Tool      │    │ • Rate Limiting │    │ • Inference     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                                               ┌─────────────────┐
                                               │   CloudWatch    │
                                               │                 │
                                               │ • Metrics       │
                                               │ • Logs          │
                                               │ • Monitoring    │
                                               └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 14+ (for Serverless Framework)
- AWS CLI configured with appropriate permissions
- AWS account with Lambda and API Gateway access

### 1. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Serverless Framework
npm install -g serverless
npm install serverless-python-requirements
```

### 2. Train the Model

```bash
python train.py
```

This generates:
- `models/churn_model.pkl` - Trained RandomForest model
- `models/encoders.pkl` - Feature encoders and scaler
- `models/metrics.json` - Model performance metrics

### 3. Test Locally

```bash
python test_api.py
```

### 4. Deploy to AWS

```bash
# Option 1: Use deployment script
chmod +x deploy.sh
./deploy.sh

# Option 2: Manual deployment
serverless deploy
```

### 5. Test Deployed API

```bash
# Get your API URL from deployment output, then:
python test_api.py https://YOUR_API_GATEWAY_URL/dev
```

## 📊 Model Details

### Dataset
- **Type**: Synthetic customer churn data (10,000 samples)
- **Features**: Age, tenure, charges, contract type, services
- **Target**: Binary classification (churn/no churn)

### Model Performance
- **Algorithm**: Random Forest Classifier
- **Accuracy**: ~85-90% (varies with synthetic data generation)
- **Features**: 9 engineered features with preprocessing

### Feature Engineering
- Categorical encoding (Label Encoder)
- Feature scaling (Standard Scaler)
- Binary encoding for Yes/No features

## 🔌 API Usage

### Endpoints

#### POST /predict
Predict customer churn probability.

**Request:**
```json
{
  "age": 35,
  "tenure": 2.5,
  "monthly_charges": 75.0,
  "total_charges": 2500.0,
  "contract_type": "Month-to-month",
  "payment_method": "Electronic check",
  "internet_service": "Fiber optic",
  "tech_support": "No",
  "online_security": "No"
}
```

**Response:**
```json
{
  "prediction": 1,
  "churn_probability": 0.73,
  "no_churn_probability": 0.27,
  "prediction_time_ms": 45.2,
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

#### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

### cURL Examples

```bash
# Predict churn
curl -X POST https://YOUR_API_URL/dev/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "age": 35,
    "tenure": 2.5,
    "monthly_charges": 75.0,
    "contract_type": "Month-to-month"
  }'

# Health check
curl https://YOUR_API_URL/dev/health
```

## 📈 Monitoring & Metrics

The API automatically logs metrics to CloudWatch:

- **PredictionLatency**: Response time in milliseconds
- **PredictionCount**: Number of predictions made
- **ChurnPrediction**: Prediction results (0/1)

### CloudWatch Dashboard
Access metrics in AWS Console → CloudWatch → Metrics → MLModel/ChurnPrediction

## 🛠️ Development

### Project Structure
```
ml-system/
├── train.py              # Model training script
├── lambda_function.py    # Lambda handler
├── requirements.txt      # Python dependencies
├── serverless.yml       # Serverless config
├── deploy.sh            # Deployment script
├── test_api.py          # Testing utilities
├── models/              # Generated model files
│   ├── churn_model.pkl
│   ├── encoders.pkl
│   └── metrics.json
└── README.md
```

### Local Testing
```bash
# Test lambda function locally
python test_api.py

# Test with custom data
python -c "
from lambda_function import lambda_handler
import json
event = {'body': json.dumps({'age': 30, 'tenure': 1.0})}
print(lambda_handler(event, None))
"
```

### Customization

#### Add New Features
1. Update `generate_synthetic_data()` in `train.py`
2. Modify `preprocess_input()` in `lambda_function.py`
3. Retrain model: `python train.py`
4. Redeploy: `serverless deploy`

#### Change Model Algorithm
```python
# In train.py, replace RandomForestClassifier with:
from sklearn.linear_model import LogisticRegression
model = LogisticRegression()
```

## 🔧 Troubleshooting

### Common Issues

**1. Model files not found**
```bash
# Ensure models are trained
python train.py
ls models/  # Should show .pkl files
```

**2. Lambda timeout**
```yaml
# Increase timeout in serverless.yml
provider:
  timeout: 60  # seconds
```

**3. Memory issues**
```yaml
# Increase memory in serverless.yml
provider:
  memorySize: 1024  # MB
```

**4. Package size too large**
```bash
# Use Lambda layers for large dependencies
# Already configured in serverless.yml
```

### Logs
```bash
# View Lambda logs
serverless logs -f predict -t

# View CloudWatch logs in AWS Console
```

## 💰 Cost Optimization

- **Lambda**: Pay per request (~$0.20 per 1M requests)
- **API Gateway**: ~$3.50 per 1M requests
- **CloudWatch**: Minimal logging costs
- **Total**: ~$4 per 1M predictions

### Cost Reduction Tips
1. Use Lambda provisioned concurrency for high traffic
2. Implement request caching in API Gateway
3. Optimize model size and memory usage
4. Use CloudWatch log retention policies

## 🔒 Security Best Practices

- API Gateway rate limiting enabled
- CORS configured for web access
- IAM roles with minimal permissions
- No sensitive data in logs
- Model files encrypted at rest

## 📝 License

MIT License - Feel free to use for commercial and personal projects.