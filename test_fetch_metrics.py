from pt_opportunity_reporter import metrics_util
import pandas as pd
import sys

project_id = sys.argv[1] if len(sys.argv) > 1 else "wortz-project-352116"

# Testing for a discovered model that we know has data
model_id = "claude-3-5-haiku"

print(f"Testing get_rpm_and_429s for {model_id}...")
rpm_df = metrics_util.get_rpm_and_429s(project_id, model_id)
print(f"RPM DataFrame size: {len(rpm_df)}")
if not rpm_df.empty:
    print(rpm_df.head())

print(f"\nTesting get_token_counts for {model_id}...")
tpm_df = metrics_util.get_token_counts(project_id, model_id)
print(f"TPM DataFrame size: {len(tpm_df)}")
if not tpm_df.empty:
    print(tpm_df.head())
