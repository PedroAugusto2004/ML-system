import json
import joblib
import numpy as np
import boto3
import logging
from datetime import datetime

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Global variables for model caching
model = None
encoders = None
cloudwatch = boto3.client('cloudwatch')

def load_model():
    """Load model and encoders (cached globally)"""
    global model, encoders
    if model is None or encoders is None:
        try:
            # Try Lambda path first, then local path
            model_paths = ['/opt/models/', 'models/']
            model_loaded = False
            
            for path in model_paths:
                try:
                    model = joblib.load(f'{path}churn_model.pkl')
                    encoders = joblib.load(f'{path}encoders.pkl')
                    logger.info(f"Model loaded successfully from {path}")
                    model_loaded = True
                    break
                except FileNotFoundError:
                    continue
            
            if not model_loaded:
                raise FileNotFoundError("Model files not found in any expected location")
                
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise e
    return model, encoders

def preprocess_input(data, encoders):
    """Preprocess input data for prediction"""
    try:
        # Extract features
        features = {
            'age': data.get('age', 40),
            'tenure': data.get('tenure', 1.0),
            'monthly_charges': data.get('monthly_charges', 65.0),
            'total_charges': data.get('total_charges', 2000.0),
            'contract_type': data.get('contract_type', 'Month-to-month'),
            'payment_method': data.get('payment_method', 'Electronic check'),
            'internet_service': data.get('internet_service', 'DSL'),
            'tech_support': data.get('tech_support', 'No'),
            'online_security': data.get('online_security', 'No')
        }
        
        # Encode categorical variables
        encoded_features = [
            features['age'],
            features['tenure'],
            features['monthly_charges'],
            features['total_charges'],
            encoders['contract_type'].transform([features['contract_type']])[0],
            encoders['payment_method'].transform([features['payment_method']])[0],
            encoders['internet_service'].transform([features['internet_service']])[0],
            1 if features['tech_support'] == 'Yes' else 0,
            1 if features['online_security'] == 'Yes' else 0
        ]
        
        # Scale features
        X = np.array(encoded_features).reshape(1, -1)
        X_scaled = encoders['scaler'].transform(X)
        
        return X_scaled
    except Exception as e:
        logger.error(f"Error preprocessing input: {str(e)}")
        raise e

def log_metrics(prediction_time, prediction_result):
    """Log metrics to CloudWatch"""
    try:
        cloudwatch.put_metric_data(
            Namespace='MLModel/ChurnPrediction',
            MetricData=[
                {
                    'MetricName': 'PredictionLatency',
                    'Value': prediction_time,
                    'Unit': 'Milliseconds',
                    'Timestamp': datetime.utcnow()
                },
                {
                    'MetricName': 'PredictionCount',
                    'Value': 1,
                    'Unit': 'Count',
                    'Timestamp': datetime.utcnow()
                },
                {
                    'MetricName': 'ChurnPrediction',
                    'Value': prediction_result,
                    'Unit': 'None',
                    'Timestamp': datetime.utcnow()
                }
            ]
        )
    except Exception as e:
        logger.warning(f"Failed to log metrics: {str(e)}")

def lambda_handler(event, context):
    """AWS Lambda handler for churn prediction"""
    start_time = datetime.now()
    
    try:
        # Parse request body
        if 'body' in event:
            body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
        else:
            body = event
        
        logger.info(f"Received request: {json.dumps(body)}")
        
        # Load model
        model, encoders = load_model()
        
        # Preprocess input
        X = preprocess_input(body, encoders)
        
        # Make prediction
        prediction = model.predict(X)[0]
        probability = model.predict_proba(X)[0]
        
        # Calculate prediction time
        prediction_time = (datetime.now() - start_time).total_seconds() * 1000
        
        # Log metrics
        log_metrics(prediction_time, int(prediction))
        
        # Prepare response
        response = {
            'prediction': int(prediction),
            'churn_probability': float(probability[1]),
            'no_churn_probability': float(probability[0]),
            'prediction_time_ms': prediction_time,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        logger.info(f"Prediction result: {response}")
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(response)
        }
        
    except Exception as e:
        logger.error(f"Error in prediction: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            })
        }

def health_check(event, context):
    """Health check endpoint"""
    try:
        model, encoders = load_model()
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'status': 'healthy',
                'timestamp': datetime.utcnow().isoformat()
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            })
        }