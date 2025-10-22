import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'processed_data.csv')
MODEL_FILE = os.path.join(os.path.dirname(__file__), 'saccs_model.pkl')

def train_model():
    """Train a Random Forest classifier and save it."""
    if not os.path.exists(DATA_FILE):
        print(f"Error: Processed data file not found at {DATA_FILE}")
        print("Please run the preprocessing script first.")
        return

    print(f"Loading processed data from {DATA_FILE}...")
    df = pd.read_csv(DATA_FILE)

    # Define features and target
    features = ['qlen_packets_norm', 'qlen_bytes_norm']
    target = 'congestion'

    X = df[features]
    y = df[target]

    # Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training Random Forest model...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate the model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.2f}")
    print("Classification Report:")
    print(classification_report(y_test, y_pred))

    # Save the trained model
    joblib.dump(model, MODEL_FILE)
    print(f"Model saved to {MODEL_FILE}")

if __name__ == '__main__':
    train_model()
