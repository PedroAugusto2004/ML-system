import requests
import json

# Test data samples
test_samples = [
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
    },
    {
        "age": 45,
        "tenure": 5.0,
        "monthly_charges": 55.0,
        "total_charges": 3000.0,
        "contract_type": "Two year",
        "payment_method": "Credit card",
        "internet_service": "DSL",
        "tech_support": "Yes",
        "online_security": "Yes"
    }
]

def test_local():
    """Test the lambda function locally"""
    from lambda_function import lambda_handler
    
    print("🧪 Testing Lambda function locally...")
    
    for i, sample in enumerate(test_samples, 1):
        print(f"\n--- Test Sample {i} ---")
        event = {"body": json.dumps(sample)}
        
        try:
            response = lambda_handler(event, None)
            result = json.loads(response['body'])
            
            print(f"Status: {response['statusCode']}")
            print(f"Prediction: {'Churn' if result['prediction'] == 1 else 'No Churn'}")
            print(f"Churn Probability: {result['churn_probability']:.3f}")
            print(f"Prediction Time: {result['prediction_time_ms']:.2f}ms")
            
        except Exception as e:
            print(f"❌ Error: {e}")

def test_api(api_url):
    """Test the deployed API"""
    print(f"🌐 Testing deployed API at {api_url}")
    
    for i, sample in enumerate(test_samples, 1):
        print(f"\n--- Test Sample {i} ---")
        
        try:
            response = requests.post(
                f"{api_url}/predict",
                json=sample,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Success!")
                print(f"Prediction: {'Churn' if result['prediction'] == 1 else 'No Churn'}")
                print(f"Churn Probability: {result['churn_probability']:.3f}")
                print(f"Prediction Time: {result['prediction_time_ms']:.2f}ms")
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        api_url = sys.argv[1]
        test_api(api_url)
    else:
        test_local()