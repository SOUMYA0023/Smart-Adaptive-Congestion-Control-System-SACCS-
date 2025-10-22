from mininet.net import Mininet
from mininet.topo import Topo
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel

import sys
import os

# Add the parent directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import SWITCH_COUNT, HOST_COUNT, BANDWIDTH, DELAY, LOSS, MAX_QUEUE_SIZE

class SaccsTopo(Topo):
    """Simple topology for SACCS."""
    def build(self, **_opts):
        # Create switches and hosts
        switches = [self.addSwitch(f's{i+1}') for i in range(SWITCH_COUNT)]
        hosts = [self.addHost(f'h{i+1}') for i in range(HOST_COUNT)]

        # Connect hosts to the first switch
        for i in range(HOST_COUNT):
            self.addLink(hosts[i], switches[0])

        # If there are multiple switches, connect them in a line
        for i in range(SWITCH_COUNT - 1):
            self.addLink(switches[i], switches[i+1], bw=BANDWIDTH, delay=DELAY, loss=LOSS, max_queue_size=MAX_QUEUE_SIZE)

def create_net():
    """Create and return a Mininet network."""
    topo = SaccsTopo()
    net = Mininet(topo=topo, link=TCLink, controller=None)
    return net

import threading
import os
from ..traffic.traffic_generator import run_iperf_test, monitor_queues
from ..control.adaptive_control import CongestionPredictor, get_recommendation
from sklearn.preprocessing import MinMaxScaler
import numpy as np

# Ensure the data directory exists
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

LOG_FILE = os.path.join(DATA_DIR, 'network_metrics.csv')

def run():
    """Create, run the network, and log metrics."""
    net = create_net()
    net.start()
    print("Network started.")
    time.sleep(1)

    duration = 20
    
    # Run monitoring in a thread
    monitor_thread = threading.Thread(target=monitor_queues, 
                                      args=(net, 's1', duration, 1, LOG_FILE))
    monitor_thread.start()

    # Run iperf and get the final bandwidth
    bandwidth = run_iperf_test(net, client_name='h1', server_name=f'h{HOST_COUNT}', duration=duration)

    monitor_thread.join()
    
    print(f"Data logged to {LOG_FILE}")
        # Integrate adaptive control logic
    predictor = CongestionPredictor()
    # We need a scaler, for now, let's create a dummy one. 
    # In a real scenario, this would be fitted on the training data distribution.
    scaler = MinMaxScaler()
    # Fit on some plausible range of queue sizes, e.g., 0 to MAX_QUEUE_SIZE
    scaler.fit(np.array([[0, 0], [MAX_QUEUE_SIZE, MAX_QUEUE_SIZE * 1024]]))

    print("\n--- Starting Real-time Adaptive Control ---")
    # This is a simplified loop for demonstration.
    # In a real implementation, this would be tightly integrated with the packet processing loop.
    for i in range(duration):
        # In a real system, you'd get these values from the switch
        # For this simulation, we'll just re-read our log file for simplicity
        try:
            df = pd.read_csv(LOG_FILE)
            last_reading = df.tail(1)
            qlen_packets = last_reading['qlen_packets'].values[0]
            qlen_bytes = last_reading['qlen_bytes'].values[0]

            # Normalize the data point
            scaled_data = scaler.transform(np.array([[qlen_packets, qlen_bytes]]))
            
            # Predict
            prediction = predictor.predict(scaled_data)
            
            # Get recommendation
            recommendation = get_recommendation(prediction[0])
            print(f"Time: {i}s, {recommendation} (Queue: {qlen_packets} packets)")

        except (FileNotFoundError, pd.errors.EmptyDataError):
            print(f"Time: {i}s, Waiting for data...")
        
        time.sleep(1)
    print("--- Adaptive Control Simulation Finished ---")


    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    run()
