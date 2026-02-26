from pt_opportunity_reporter import metrics_util
from google.cloud import monitoring_v3
import time
import sys

project_id = sys.argv[1] if len(sys.argv) > 1 else "wortz-project-352116"
days = 14
metric = "aiplatform.googleapis.com/publisher/online_serving/token_count"

client = monitoring_v3.MetricServiceClient()
project_name = f"projects/{project_id}"
now = time.time()
interval = monitoring_v3.TimeInterval(
    end_time={"seconds": int(now), "nanos": 0},
    start_time={"seconds": int(now - (days * 24 * 3600)), "nanos": 0},
)

print(f"Listing ALL labels for {metric}...")
results = list(client.list_time_series(request={
    "name": project_name,
    "filter": f'metric.type = "{metric}"',
    "interval": interval,
    "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.HEADERS
}))

for series in results:
    labels = {**series.resource.labels, **series.metric.labels}
    print(f"  Labels: {labels}")
    series_model_id = (labels.get("base_model_id") or 
                      labels.get("model_id") or 
                      labels.get("base_model") or
                      labels.get("model_user_id"))
    print(f"    Derived Model ID: {series_model_id}")
