# 🚀 Quick Start Guide

Get your ML Churn Prediction API running in 5 minutes!

## ⚡ Super Quick Setup

```bash
# 1. Install dependencies and train model
python setup.py

# 2. Test locally
python example_usage.py

# 3. Deploy to AWS (requires AWS CLI setup)
npm install -g serverless
serverless deploy
```

## 🧪 Test the API

### Local Testing
```bash
python test_api.py
```

### Example Predictions
```bash
python example_usage.py
```

### Manual Test
```python
from lambda_function import lambda_handler
import json

# Test data
customer = {
    "age": 35,
    "tenure": 2.5,
    "monthly_charges": 75.0,
    "contract_type": "Month-to-month"
}

# Make prediction
event = {"body": json.dumps(customer)}
response = lambda_handler(event, None)
print(response)
```

## 📊 Expected Results

The model predicts customer churn with ~67% accuracy:

- **High Risk**: Month-to-month contracts, electronic check payments, short tenure
- **Low Risk**: Long-term contracts, credit card payments, long tenure
- **Medium Risk**: Mixed characteristics

## 🔧 Troubleshooting

**Model not found?**
```bash
python train.py
```

**Dependencies missing?**
```bash
pip install -r requirements.txt
```

**AWS deployment issues?**
```bash
aws configure  # Set up AWS credentials
npm install serverless-python-requirements
```

## 📈 Next Steps

1. **Customize the model**: Edit `train.py` to add features or change algorithms
2. **Monitor performance**: Check CloudWatch metrics after deployment
3. **Scale up**: Use Lambda provisioned concurrency for high traffic
4. **Add security**: Implement API keys or JWT authentication

## 🎯 API Endpoints

- `POST /predict` - Make churn predictions
- `GET /health` - Health check

## 💡 Pro Tips

- First prediction is slower (cold start) - subsequent ones are ~16ms
- Model automatically handles missing fields with defaults
- CloudWatch logs all predictions for monitoring
- Use the health endpoint for load balancer checks

Ready to deploy? Run `serverless deploy` and start predicting churn! 🎉