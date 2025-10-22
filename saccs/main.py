# Main script to run the SACCS

from simulation.mininet_topology import run as run_simulation

def main():
    print("Starting Smart Adaptive Congestion Control System (SACCS)")
    print("Starting network simulation...")
    # This will start the Mininet CLI. You can run commands like 'h1 ping h2'.
    # To exit, type 'exit' in the Mininet CLI.
    run_simulation()
    print("Network simulation finished.")

if __name__ == '__main__':
    main()
