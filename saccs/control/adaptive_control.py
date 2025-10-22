import joblib
import pandas as pd
import os

MODEL_FILE = os.path.join(os.path.dirname(__file__), '..', 'ml', 'saccs_model.pkl')

class CongestionPredictor:
    def __init__(self):
        """Load the trained model."""
        if not os.path.exists(MODEL_FILE):
            raise FileNotFoundError(f"Model file not found at {MODEL_FILE}. Please train the model first.")
        self.model = joblib.load(MODEL_FILE)
        print("Congestion prediction model loaded.")

    def predict(self, data):
        """Predict congestion based on input data."""
        # The model expects a DataFrame with specific column names
        df = pd.DataFrame(data, columns=['qlen_packets_norm', 'qlen_bytes_norm'])
        prediction = self.model.predict(df)
        return prediction

def get_recommendation(prediction):
    """Return a recommended action based on the prediction."""
    if prediction == 1:
        return "Congestion detected! Recommendation: Reduce sending rate."
    else:
        return "No congestion detected. Recommendation: Maintain current sending rate."
