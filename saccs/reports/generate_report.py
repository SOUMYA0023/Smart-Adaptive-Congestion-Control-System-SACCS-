from fpdf import FPDF
import pandas as pd
import os
import matplotlib.pyplot as plt

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'processed_data.csv')
REPORT_DIR = os.path.dirname(__file__)
CHART_FILE = os.path.join(REPORT_DIR, 'performance_chart.png')
REPORT_FILE = os.path.join(REPORT_DIR, 'SACCS_Performance_Report.pdf')

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'SACCS Performance Report', 0, 1, 'C')

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_report():
    """Generate a PDF report with performance metrics and charts."""
    if not os.path.exists(DATA_FILE):
        print(f"Error: Data file not found at {DATA_FILE}")
        return

    df = pd.read_csv(DATA_FILE)

    # --- Generate Chart ---
    plt.figure(figsize=(10, 6))
    plt.plot(df['timestamp'], df['qlen_packets'], label='Queue Length (Packets)')
    plt.xlabel('Time (s)')
    plt.ylabel('Queue Length')
    plt.title('Network Performance Over Time')
    plt.legend()
    plt.grid(True)
    plt.savefig(CHART_FILE)
    plt.close()

    # --- Create PDF ---
    pdf = PDF()
    pdf.add_page()
    pdf.set_font('Arial', '', 12)

    pdf.cell(0, 10, '1. Summary of Performance', 0, 1, 'L')
    
    avg_qlen = df['qlen_packets'].mean()
    max_qlen = df['qlen_packets'].max()
    congestion_events = df['congestion'].sum()
    total_time = df['timestamp'].max()

    pdf.cell(0, 10, f"  - Average Queue Length: {avg_qlen:.2f} packets", 0, 1, 'L')
    pdf.cell(0, 10, f"  - Maximum Queue Length: {max_qlen} packets", 0, 1, 'L')
    pdf.cell(0, 10, f"  - Total Congestion Events Detected: {congestion_events}", 0, 1, 'L')
    pdf.cell(0, 10, f"  - Total Simulation Time: {total_time:.2f} seconds", 0, 1, 'L')

    pdf.ln(10)
    pdf.cell(0, 10, '2. Performance Chart', 0, 1, 'L')
    pdf.image(CHART_FILE, x=10, y=None, w=190)

    pdf.output(REPORT_FILE)
    print(f"Report generated: {REPORT_FILE}")

    # Clean up the chart image
    if os.path.exists(CHART_FILE):
        os.remove(CHART_FILE)

if __name__ == '__main__':
    generate_report()
