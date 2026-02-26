import time
import pandas as pd
from google.cloud import monitoring_v3
from pt_opportunity_reporter import metrics_util

def diagnostic(project_id):
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    # Check last 7 days to be safe
    now = time.time()
    interval = monitoring_v3.TimeInterval(
        end_time={"seconds": int(now), "nanos": 0},
        start_time={"seconds": int(now - (7 * 24 * 3600)), "nanos": 0},
    )

    all_metrics = metrics_util.RPM_METRICS + metrics_util.TPM_METRICS + metrics_util.INPUT_TOKEN_METRICS + metrics_util.OUTPUT_TOKEN_METRICS
    all_metrics = list(set(all_metrics))

    print(f"--- Diagnostic for Project: {project_id} ---")
    
    found_any = False
    for metric_type in all_metrics:
        try:
            results = client.list_time_series(
                request={
                    "name": project_name,
                    "filter": f'metric.type = "{metric_type}"',
                    "interval": interval,
                    "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.HEADERS,
                }
            )
            
            count = 0
            series_list = list(results)
            if series_list:
                print(f"\n[FOUND] Metric: {metric_type}")
                found_any = True
                for series in series_list:
                    labels = {**series.resource.labels, **series.metric.labels}
                    print(f"  - Labels: {labels}")
                    count += 1
            
        except Exception as e:
            print(f"Error checking {metric_type}: {e}")

    if not found_any:
        print("\n[ALERT] No relevant metrics found at all in the last 7 days.")

if __name__ == "__main__":
    import sys
    project = sys.argv[1] if len(sys.argv) > 1 else "wortz-project-352116"
    diagnostic(project)
