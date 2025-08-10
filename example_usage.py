#!/usr/bin/env python3
"""
Example usage of the ML Churn Prediction API
Shows different ways to interact with the API
"""

import requests
import json
from lambda_function import lambda_handler

# Example customer data
customers = [
    {
        "name": "High Risk Customer",
        "data": {
            "age": 25,
            "tenure": 0.5,
            "monthly_charges": 95.0,
            "total_charges": 500.0,
            "contract_type": "Month-to-month",
            "payment_method": "Electronic check",
            "internet_service": "Fiber optic",
            "tech_support": "No",
            "online_security": "No"
        }
    },
    {
        "name": "Low Risk Customer", 
        "data": {
            "age": 45,
            "tenure": 8.0,
            "monthly_charges": 45.0,
            "total_charges": 4000.0,
            "contract_type": "Two year",
            "payment_method": "Credit card",
            "internet_service": "DSL",
            "tech_support": "Yes",
            "online_security": "Yes"
        }
    },
    {
        "name": "Medium Risk Customer",
        "data": {
            "age": 35,
            "tenure": 3.0,
            "monthly_charges": 65.0,
            "total_charges": 2000.0,
            "contract_type": "One year",
            "payment_method": "Bank transfer",
            "internet_service": "Fiber optic",
            "tech_support": "No",
            "online_security": "Yes"
        }
    }
]

def test_local_api():
    """Test the API using local Lambda function"""
    print("🏠 Testing Local API")
    print("="*50)
    
    for customer in customers:
        print(f"\n👤 {customer['name']}:")
        print(f"   Data: {json.dumps(customer['data'], indent=2)}")
        
        # Create Lambda event
        event = {"body": json.dumps(customer['data'])}
        
        try:
            response = lambda_handler(event, None)
            result = json.loads(response['body'])
            
            if response['statusCode'] == 200:
                risk_level = "HIGH" if result['churn_probability'] > 0.7 else \
                           "MEDIUM" if result['churn_probability'] > 0.3 else "LOW"
                
                print(f"   🎯 Prediction: {'WILL CHURN' if result['prediction'] == 1 else 'WILL NOT CHURN'}")
                print(f"   📊 Churn Probability: {result['churn_probability']:.1%}")
                print(f"   ⚠️  Risk Level: {risk_level}")
                print(f"   ⏱️  Response Time: {result['prediction_time_ms']:.1f}ms")
            else:
                print(f"   ❌ Error: {result}")
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")

def test_deployed_api(api_url):
    """Test the deployed API"""
    print(f"☁️ Testing Deployed API: {api_url}")
    print("="*50)
    
    for customer in customers:
        print(f"\n👤 {customer['name']}:")
        
        try:
            response = requests.post(
                f"{api_url}/predict",
                json=customer['data'],
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                risk_level = "HIGH" if result['churn_probability'] > 0.7 else \
                           "MEDIUM" if result['churn_probability'] > 0.3 else "LOW"
                
                print(f"   🎯 Prediction: {'WILL CHURN' if result['prediction'] == 1 else 'WILL NOT CHURN'}")
                print(f"   📊 Churn Probability: {result['churn_probability']:.1%}")
                print(f"   ⚠️  Risk Level: {risk_level}")
                print(f"   ⏱️  Response Time: {result['prediction_time_ms']:.1f}ms")
            else:
                print(f"   ❌ HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Request failed: {e}")

def test_health_check(api_url=None):
    """Test the health check endpoint"""
    if api_url:
        print(f"\n🏥 Testing Health Check: {api_url}/health")
        try:
            response = requests.get(f"{api_url}/health", timeout=10)
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Status: {result['status']}")
            else:
                print(f"   ❌ Health check failed: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Health check error: {e}")
    else:
        print("\n🏥 Testing Local Health Check")
        from lambda_function import health_check
        try:
            response = health_check({}, None)
            result = json.loads(response['body'])
            print(f"   ✅ Status: {result['status']}")
        except Exception as e:
            print(f"   ❌ Health check error: {e}")

def show_curl_examples(api_url):
    """Show cURL command examples"""
    print(f"\n📋 cURL Examples for {api_url}")
    print("="*50)
    
    print("\n1. Predict churn:")
    print(f"""curl -X POST {api_url}/predict \\
  -H 'Content-Type: application/json' \\
  -d '{{
    "age": 35,
    "tenure": 2.5,
    "monthly_charges": 75.0,
    "contract_type": "Month-to-month",
    "payment_method": "Electronic check"
  }}'""")
    
    print(f"\n2. Health check:")
    print(f"curl {api_url}/health")

def main():
    """Main function"""
    import sys
    
    print("🤖 ML Churn Prediction API - Example Usage")
    print("="*60)
    
    # Always test local first
    test_local_api()
    test_health_check()
    
    # Test deployed API if URL provided
    if len(sys.argv) > 1:
        api_url = sys.argv[1].rstrip('/')
        test_deployed_api(api_url)
        test_health_check(api_url)
        show_curl_examples(api_url)
    else:
        print("\n💡 To test deployed API, run:")
        print("   python example_usage.py https://YOUR_API_GATEWAY_URL/dev")

if __name__ == "__main__":
    main()