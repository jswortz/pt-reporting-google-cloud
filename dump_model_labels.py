import time
from google.cloud import monitoring_v3

def dump_all_model_labels(project_id):
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    now = time.time()
    duration_hours = 168 # 7 days
    interval = monitoring_v3.TimeInterval(
        end_time={"seconds": int(now), "nanos": 0},
        start_time={"seconds": int(now - (duration_hours * 3600)), "nanos": 0},
    )

    metrics_to_check = [
        "aiplatform.googleapis.com/quota/generate_content_requests_per_minute_per_project_per_base_model/usage",
        "aiplatform.googleapis.com/quota/online_prediction_requests_per_base_model/usage",
        "aiplatform.googleapis.com/prediction/online/prediction_count",
        "aiplatform.googleapis.com/publisher/online_serving/model_invocation_count"
    ]
    
    unique_labels = {}
    
    for metric_type in metrics_to_check:
        print(f"\nMetric: {metric_type}")
        try:
            results = client.list_time_series(
                request={
                    "name": project_name,
                    "filter": f'metric.type = "{metric_type}"',
                    "interval": interval,
                    "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.HEADERS,
                }
            )
            
            for series in results:
                combined = {**series.resource.labels, **series.metric.labels}
                # Track unique combinations of model-related labels
                model_keys = ["base_model_id", "model_id", "base_model", "model_user_id", "publisher"]
                relevant = {k: combined.get(k) for k in model_keys if combined.get(k)}
                label_tuple = tuple(sorted(relevant.items()))
                if label_tuple not in unique_labels:
                    unique_labels[label_tuple] = True
                    print(f"  Found: {relevant}")
        except Exception as e:
            print(f"  Error: {e}")

if __name__ == "__main__":
    import sys
    project_id = sys.argv[1] if len(sys.argv) > 1 else "wortz-project-352116"
    dump_all_model_labels(project_id)
