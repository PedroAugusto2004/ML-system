import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import json
import os

def generate_synthetic_data(n_samples=10000):
    """Generate synthetic customer churn data"""
    np.random.seed(42)
    
    data = {
        'age': np.random.normal(40, 15, n_samples).astype(int),
        'tenure': np.random.exponential(2, n_samples),
        'monthly_charges': np.random.normal(65, 20, n_samples),
        'total_charges': np.random.normal(2000, 1000, n_samples),
        'contract_type': np.random.choice(['Month-to-month', 'One year', 'Two year'], n_samples, p=[0.5, 0.3, 0.2]),
        'payment_method': np.random.choice(['Electronic check', 'Credit card', 'Bank transfer'], n_samples, p=[0.4, 0.3, 0.3]),
        'internet_service': np.random.choice(['DSL', 'Fiber optic', 'No'], n_samples, p=[0.4, 0.4, 0.2]),
        'tech_support': np.random.choice(['Yes', 'No'], n_samples, p=[0.3, 0.7]),
        'online_security': np.random.choice(['Yes', 'No'], n_samples, p=[0.3, 0.7])
    }
    
    df = pd.DataFrame(data)
    
    # Create churn based on logical rules
    churn_prob = (
        0.1 +  # base probability
        0.3 * (df['contract_type'] == 'Month-to-month') +
        0.2 * (df['monthly_charges'] > 80) +
        0.15 * (df['tenure'] < 1) +
        0.1 * (df['tech_support'] == 'No') +
        0.1 * (df['payment_method'] == 'Electronic check')
    )
    
    df['churn'] = np.random.binomial(1, churn_prob)
    return df

def preprocess_data(df):
    """Preprocess the data for training"""
    # Handle categorical variables
    le_contract = LabelEncoder()
    le_payment = LabelEncoder()
    le_internet = LabelEncoder()
    
    df['contract_type_encoded'] = le_contract.fit_transform(df['contract_type'])
    df['payment_method_encoded'] = le_payment.fit_transform(df['payment_method'])
    df['internet_service_encoded'] = le_internet.fit_transform(df['internet_service'])
    df['tech_support_encoded'] = (df['tech_support'] == 'Yes').astype(int)
    df['online_security_encoded'] = (df['online_security'] == 'Yes').astype(int)
    
    # Select features
    features = ['age', 'tenure', 'monthly_charges', 'total_charges', 
                'contract_type_encoded', 'payment_method_encoded', 
                'internet_service_encoded', 'tech_support_encoded', 
                'online_security_encoded']
    
    X = df[features]
    y = df['churn']
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Save encoders and scaler
    encoders = {
        'contract_type': le_contract,
        'payment_method': le_payment,
        'internet_service': le_internet,
        'scaler': scaler,
        'feature_names': features
    }
    
    return X_scaled, y, encoders

def train_model():
    """Train the churn prediction model"""
    print("Generating synthetic data...")
    df = generate_synthetic_data()
    
    print("Preprocessing data...")
    X, y, encoders = preprocess_data(df)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("Training model...")
    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Create models directory
    os.makedirs('models', exist_ok=True)
    
    # Save model and encoders
    joblib.dump(model, 'models/churn_model.pkl')
    joblib.dump(encoders, 'models/encoders.pkl')
    
    # Save model metrics
    metrics = {
        'accuracy': float(accuracy),
        'feature_importance': {
            feature: float(importance) 
            for feature, importance in zip(encoders['feature_names'], model.feature_importances_)
        }
    }
    
    with open('models/metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print("Model and encoders saved successfully!")
    return model, encoders, metrics

if __name__ == "__main__":
    train_model()