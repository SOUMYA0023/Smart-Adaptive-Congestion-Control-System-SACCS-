import streamlit as st
import pandas as pd
import plotly.express as px
import os
import time

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'processed_data.csv')

st.set_page_config(page_title="SACCS Dashboard", layout="wide")

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return None

def main():
    st.title("Smart Adaptive Congestion Control System (SACCS) Dashboard")

    st.header("Live Network Metrics")

    placeholder = st.empty()

    while True:
        df = load_data()

        with placeholder.container():
            if df is not None and not df.empty:
                st.subheader("Queue Length Over Time")
                fig_qlen = px.line(df, x='timestamp', y=['qlen_packets', 'qlen_bytes'], 
                                   title='Queue Length (Packets and Bytes)',
                                   labels={'value': 'Queue Size', 'variable': 'Metric'})
                st.plotly_chart(fig_qlen, use_container_width=True)

                st.subheader("Congestion Prediction")
                df['congestion_status'] = df['congestion'].apply(lambda x: 'Congestion' if x == 1 else 'No Congestion')
                fig_congestion = px.scatter(df, x='timestamp', y='congestion', 
                                          color='congestion_status',
                                          title='Congestion Events Over Time',
                                          labels={'congestion': 'Congestion State'})
                st.plotly_chart(fig_congestion, use_container_width=True)
                
                st.subheader("Raw Data")
                st.dataframe(df)
            else:
                st.warning("No data found. Please run the simulation to generate data.")

        time.sleep(5)

if __name__ == '__main__':
    main()
