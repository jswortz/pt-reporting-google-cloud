import pandas as pd
import numpy as np
import datetime

def generate_mock_data(hours=24, spiky=False):
    """Generates mock time series data for RPM and TPM."""
    now = datetime.datetime.now()
    times = [now - datetime.timedelta(minutes=5*i) for i in range(hours * 12)]
    times.reverse()
    
    # Base load
    base_rpm = 50
    base_tpm = 50000
    
    if spiky:
        # Add intermittent spikes
        rpm_values = [base_rpm + (200 if i % 10 == 0 else np.random.normal(0, 5)) for i in range(len(times))]
        tpm_values = [base_tpm + (500000 if i % 10 == 0 else np.random.normal(0, 5000)) for i in range(len(times))]
    else:
        # Steady load
        rpm_values = [base_rpm + np.random.normal(0, 2) for i in range(len(times))]
        tpm_values = [base_tpm + np.random.normal(0, 1000) for i in range(len(times))]

    rpm_df = pd.DataFrame({"timestamp": times, "value": np.maximum(0, rpm_values)})
    tpm_df = pd.DataFrame({"timestamp": times, "value": np.maximum(0, tpm_values)})
    
    return rpm_df, tpm_df

if __name__ == "__main__":
    import analyzer
    import visualizer
    
    print("Generating Spiky mock data...")
    rpm_df, tpm_df = generate_mock_data(spiky=True)
    
    analysis = analyzer.analyze_utilization(rpm_df, tpm_df, "gemini-1.5-pro")
    print(f"Strategy: {analysis['strategy']}")
    print(f"Required GSUs: {analysis['required_gsus']}")
    
    rpm_p, tpm_p = visualizer.create_utilization_charts(rpm_df, tpm_df, "mock-project", "gemini-1.5-pro")
    print(f"Charts saved to {rpm_p}, {tpm_p}")
