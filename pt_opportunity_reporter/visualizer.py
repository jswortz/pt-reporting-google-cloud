import matplotlib.pyplot as plt
import pandas as pd
import os

def create_utilization_charts(rpm_df, tpm_df, project_id, model_id, output_dir="static"):
    """
    Creates static PNG charts for the PDF report using matplotlib.
    Includes error counts on the RPM chart if available.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # RPM Chart
    plt.figure(figsize=(10, 5))
    ax1 = plt.gca()
    ax1.plot(rpm_df['timestamp'], rpm_df['value'], marker='o', linestyle='-', color='tab:blue', label='RPM')
    ax1.set_xlabel('Time')
    ax1.set_ylabel('Requests per Minute', color='tab:blue')
    ax1.tick_params(axis='y', labelcolor='tab:blue')
    
    # Check for errors
    has_errors = 'error_count' in rpm_df.columns and rpm_df['error_count'].sum() > 0
    if has_errors:
        ax2 = ax1.twinx()
        ax2.bar(rpm_df['timestamp'], rpm_df['error_count'], alpha=0.3, color='#d93025', label='429 Errors', width=0.01)
        ax2.set_ylabel('429 Error Count', color='#d93025')
        ax2.tick_params(axis='y', labelcolor='#d93025')
        plt.title(f'RPM & 429 Errors - {model_id} - {project_id}')
    else:
        plt.title(f'Invocations (RPM) - {model_id} - {project_id}')

    ax1.grid(True, alpha=0.3)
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
