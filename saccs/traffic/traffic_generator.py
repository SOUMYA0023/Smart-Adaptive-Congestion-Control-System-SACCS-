import time
import re
import csv
from mininet.net import Mininet

def run_iperf_test(net: Mininet, client_name='h1', server_name='h2', duration=10):
    """Run iperf test and parse the output to get bandwidth."""
    client = net.get(client_name)
    server = net.get(server_name)

    server.cmd('iperf -s &')
    client_output = client.cmd(f'iperf -c {server.IP()} -t {duration}')
    server.cmd('kill %iperf')

    # Parse bandwidth from iperf output
    match = re.search(r'(\d+\.?\d*\s+[M|K]bits/sec)', client_output)
    bandwidth = match.group(1) if match else '0 Mbits/sec'
    print(f"Iperf test completed. Bandwidth: {bandwidth}")
    return bandwidth


def monitor_queues(net: Mininet, switch_name='s1', duration=10, interval=1, log_file=None):
    """Monitor the queue size and log it to a file."""
    switch = net.get(switch_name)
    num_interfaces = len(switch.intfList())
    if num_interfaces < 2:
        return
    monitoring_interface = f'{switch_name}-eth{num_interfaces}'

    writer = None
    if log_file:
        f = open(log_file, 'w')
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'qlen_packets', 'qlen_bytes'])

    start_time = time.time()
    while time.time() - start_time < duration:
        qlen_output = switch.cmd(f'tc -s qdisc show dev {monitoring_interface}')
        match = re.search(r'backlog\s+(\d+)b\s+(\d+)p', qlen_output)
        qlen_bytes, qlen_packets = (int(match.group(1)), int(match.group(2))) if match else (0, 0)
        
        current_time = time.time() - start_time
        print(f"Time: {current_time:.2f}s, Queue: {qlen_packets} packets, {qlen_bytes} bytes")
        
        if writer:
            writer.writerow([f"{current_time:.2f}", qlen_packets, qlen_bytes])

        time.sleep(interval)

    if log_file:
        f.close()
    print("Queue monitoring finished.")
