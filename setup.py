#!/usr/bin/env python3
"""
Setup script for ML Churn Prediction API
Handles initial setup, training, and local testing
"""

import os
import sys
import subprocess
import json

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return None

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    # Check Python packages
    required_packages = ['pandas', 'scikit-learn', 'joblib', 'numpy', 'boto3']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"📦 Installing missing packages: {', '.join(missing_packages)}")
        run_command(f"pip install {' '.join(missing_packages)}", "Installing Python packages")
    else:
        print("✅ All Python packages are installed")

def train_model():
    """Train the ML model"""
    if not os.path.exists('models'):
        print("🤖 Training ML model...")
        result = run_command("python train.py", "Model training")
        if result is None:
            return False
    else:
        print("✅ Model already exists")
    return True

def test_local():
    """Test the API locally"""
    print("🧪 Testing API locally...")
    result = run_command("python test_api.py", "Local API testing")
    return result is not None

def show_deployment_info():
    """Show deployment information"""
    print("\n" + "="*60)
    print("🚀 SETUP COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\n📋 Next Steps:")
    print("1. Install Serverless Framework: npm install -g serverless")
    print("2. Configure AWS credentials: aws configure")
    print("3. Deploy to AWS: serverless deploy")
    print("4. Test deployed API: python test_api.py YOUR_API_URL")
    
    print("\n📊 Model Performance:")
    if os.path.exists('models/metrics.json'):
        with open('models/metrics.json', 'r') as f:
            metrics = json.load(f)
        print(f"   Accuracy: {metrics['accuracy']:.3f}")
        print("   Top Features:")
        sorted_features = sorted(metrics['feature_importance'].items(), 
                               key=lambda x: x[1], reverse=True)[:3]
        for feature, importance in sorted_features:
            print(f"   - {feature}: {importance:.3f}")
    
    print("\n🔗 Useful Commands:")
    print("   Local test: python test_api.py")
    print("   Retrain model: python train.py")
    print("   Deploy: serverless deploy")
    print("   View logs: serverless logs -f predict -t")

def main():
    """Main setup function"""
    print("🎯 ML Churn Prediction API Setup")
    print("="*40)
    
    # Check and install dependencies
    check_dependencies()
    
    # Train model
    if not train_model():
        print("❌ Setup failed during model training")
        sys.exit(1)
    
    # Test locally
    if not test_local():
        print("⚠️ Local testing had issues, but setup continues...")
    
    # Show deployment info
    show_deployment_info()

if __name__ == "__main__":
    main()