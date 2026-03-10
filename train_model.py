import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score
import pickle

def load_and_prepare_data():
    # Load the dataset directly from local path
    local_path = "../winequality-red.csv"
    print(f"Loading dataset from {local_path}...")
    df = pd.read_csv(local_path, sep=';')
    
    print(f"Dataset loaded with shape: {df.shape}")
    
    # Target Variable: quality (0-10)
    # Convert to classes:
    # 0 -> Low (<= 4)
    # 1 -> Medium (5-6)
    # 2 -> High (>= 7)
    
    def map_quality(q):
        if q <= 4:
            return 0
        elif q <= 6:
            return 1
        else:
            return 2
            
    df['quality'] = df['quality'].apply(map_quality)
    
    # Separate features and target
    X = df.drop('quality', axis=1)
    y = df['quality']
    
    return X, y

def train_and_export_model():
    X, y = load_and_prepare_data()
    
    # Train test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Standardize the features
    print("Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Logistic Regression model
    print("Training Logistic Regression model...")
    # Using max_iter=1000 since LogisticRegression might need more iterations to converge on standardized data sometimes
    model = LogisticRegression(max_iter=1000, multi_class='multinomial', solver='lbfgs')
    model.fit(X_train_scaled, y_train)
    
    # Calculate accuracy
    y_pred = model.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy on Test Set: {acc * 100:.2f}%")
    
    # Ensure columns match for the frontend form feature inputs
    print("Features expected by the model:", X.columns.tolist())
    
    # Export model and scaler
    with open('model.pkl', 'wb') as f:
        pickle.dump(model, f)
    with open('scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
        
    print("Saved model to 'model.pkl' and scaler to 'scaler.pkl'")
    
if __name__ == "__main__":
    train_and_export_model()
