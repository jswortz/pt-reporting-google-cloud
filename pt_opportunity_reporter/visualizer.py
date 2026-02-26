import matplotlib.pyplot as plt
import pandas as pd
import os

def create_utilization_charts(rpm_df, tpm_df, project_id, model_id, output_dir="static"):
    """
    Creates static PNG charts for the PDF report using matplotlib.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # RPM Chart
    plt.figure(figsize=(10, 5))
    plt.plot(rpm_df['timestamp'], rpm_df['value'], marker='o', linestyle='-', color='tab:blue', label='RPM')
    plt.title(f'Invocations (RPM) - {model_id} - {project_id}')
    plt.xlabel('Time')
    plt.ylabel('Requests per Minute')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    rpm_path = os.path.join(output_dir, "rpm_chart.png")
    plt.savefig(rpm_path)
    plt.close()

    # TPM Chart
    plt.figure(figsize=(10, 5))
    plt.plot(tpm_df['timestamp'], tpm_df['value'], linestyle='-', color='tab:red', label='TPM')
    plt.title(f'Throughput (TPM) - {model_id} - {project_id}')
    plt.xlabel('Time')
    plt.ylabel('Tokens per Minute')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    tpm_path = os.path.join(output_dir, "tpm_chart.png")
    plt.savefig(tpm_path)
    plt.close()

    return rpm_path, tpm_path
