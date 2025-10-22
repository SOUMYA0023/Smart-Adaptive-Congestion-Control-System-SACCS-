import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import os
import sys

# Add the parent directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import MAX_QUEUE_SIZE

DATA_DIR = os.path.dirname(__file__)
RAW_DATA_FILE = os.path.join(DATA_DIR, 'network_metrics.csv')
PROCESSED_DATA_FILE = os.path.join(DATA_DIR, 'processed_data.csv')

# Define congestion threshold as 50% of the max queue size
CONGESTION_THRESHOLD = MAX_QUEUE_SIZE * 0.5

def preprocess_data():
    """Load, preprocess, and label the collected network data."""
    if not os.path.exists(RAW_DATA_FILE):
        print(f"Error: Raw data file not found at {RAW_DATA_FILE}")
        print("Please run the simulation first to generate data.")
        return

    print(f"Loading data from {RAW_DATA_FILE}...")
    df = pd.read_csv(RAW_DATA_FILE)

    # Normalize the data
    scaler = MinMaxScaler()
    df[['qlen_packets_norm', 'qlen_bytes_norm']] = scaler.fit_transform(df[['qlen_packets', 'qlen_bytes']])

    # Label the data
    df['congestion'] = (df['qlen_packets'] > CONGESTION_THRESHOLD).astype(int)

    # Save the processed data
    df.to_csv(PROCESSED_DATA_FILE, index=False)
    print(f"Processed data saved to {PROCESSED_DATA_FILE}")
    print("\nProcessed Data Head:")
    print(df.head())

if __name__ == '__main__':
    preprocess_data()
