import datetime
import time
import pandas as pd
from google.cloud import monitoring_v3

# Metric sets for broader discovery and reporting
RPM_METRICS = [
    "aiplatform.googleapis.com/quota/generate_content_requests_per_minute_per_project_per_base_model/usage",
    "aiplatform.googleapis.com/quota/online_prediction_requests_per_base_model/usage",
    "aiplatform.googleapis.com/publisher/online_serving/model_invocation_count",
    "aiplatform.googleapis.com/prediction/online/prediction_count"
]

TPM_METRICS = [
    "aiplatform.googleapis.com/publisher/online_serving/consumed_token_throughput",
    "aiplatform.googleapis.com/quota/generate_content_input_tokens_per_minute_per_base_model/usage",
    "aiplatform.googleapis.com/quota/online_prediction_tokens_per_minute_per_base_model/usage",
    "aiplatform.googleapis.com/publisher/online_serving/token_count",
    "aiplatform.googleapis.com/publisher/online_serving/tokens",
    "aiplatform.googleapis.com/quota/online_prediction_input_tokens_per_minute_per_base_model/usage",
    "aiplatform.googleapis.com/publisher/online_serving/output_token_count"
]

# Granular metrics for GSU calculation
# Refs: 
# https://docs.cloud.google.com/vertex-ai/generative-ai/docs/provisioned-throughput/measure-provisioned-throughput
# https://docs.cloud.google.com/vertex-ai/generative-ai/docs/provisioned-throughput/purchase-provisioned-throughput

INPUT_TOKEN_METRICS = [
    "aiplatform.googleapis.com/quota/generate_content_input_tokens_per_minute_per_base_model/usage",
    "aiplatform.googleapis.com/quota/online_prediction_input_tokens_per_minute_per_base_model/usage"
]

OUTPUT_TOKEN_METRICS = [
    "aiplatform.googleapis.com/publisher/online_serving/output_token_count"
]

EXCEEDED_METRICS = [
    "aiplatform.googleapis.com/quota/generate_content_requests_per_minute_per_project_per_base_model/exceeded",
    "aiplatform.googleapis.com/quota/online_prediction_requests_per_base_model/exceeded",
    "aiplatform.googleapis.com/quota/online_prediction_tokens_per_minute_per_base_model/exceeded"
]

# Non-model IDs to exclude
EXCLUDE_MODELS = [
    "count-tokens",
    "imagegeneration",
    "image-generation",
    "health-check"
]

def normalize_model_id(model_id: str) -> str:
    """Normalizes model IDs by removing common prefixes and suffixes."""
    if not model_id:
        return ""
    
    # Clean up full resource names
    if "/" in model_id:
        model_id = model_id.split("/")[-1]
        
    # Remove common prefixes
    prefixes = ["anthropic-", "google-", "meta-", "mistral-"]
    for prefix in prefixes:
        if model_id.startswith(prefix):
            model_id = model_id[len(prefix):]
            break
            
    # Remove version suffixes like @20240620
    if "@" in model_id:
        model_id = model_id.split("@")[0]
        
    return model_id

# Legacy constants for compatibility if needed, but we should use the sets above
METRIC_REQUEST_USAGE = RPM_METRICS[0]
METRIC_TOKEN_USAGE = TPM_METRICS[0]
METRIC_CLAUDE_REQUESTS = RPM_METRICS[1]
METRIC_CLAUDE_TOKENS = TPM_METRICS[1]

def list_active_models(project_id: str, duration_hours: int = 168):
    """
    Scans for active models in the project based on quota usage metrics.
    168 hours = 7 days default lookback for discovery.
    """
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    now = time.time()
    interval = monitoring_v3.TimeInterval(
        end_time={"seconds": int(now), "nanos": 0},
        start_time={"seconds": int(now - (duration_hours * 3600)), "nanos": 0},
    )

    models = set()
    discovery_metrics = list(set(RPM_METRICS + TPM_METRICS))
    
    for metric_type in discovery_metrics:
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
                # Try common labels for model IDs in both metric and resource labels
                labels = {**series.resource.labels, **series.metric.labels}
                model_id = (labels.get("base_model_id") or 
                            labels.get("model_id") or 
                            labels.get("base_model") or
                            labels.get("model_user_id")) # Common for prediction metrics
                
                if model_id:
                    normalized = normalize_model_id(model_id)
                    if normalized and normalized not in EXCLUDE_MODELS:
                        models.add(normalized)
        except Exception as e:
            print(f"Warning: Discovery for {metric_type} failed: {e}")
            
    # If no models found, return empty list (no fallbacks)
    return list(models)

def fetch_metrics(project_id: str, model_id: str, metric_types: list, duration_hours: int = 24, label_filter: dict = None):
    """
    Fetches metrics from Google Cloud Monitoring.
    Optional label_filter: dict for metric label filtering (e.g. {"type": "input"})
    """
    if isinstance(metric_types, str):
        metric_types = [metric_types]
        
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    now = time.time()
    seconds = int(now)
    nanos = int((now - seconds) * 10**9)
    interval = monitoring_v3.TimeInterval(
        end_time={"seconds": seconds, "nanos": nanos},
        start_time={"seconds": seconds - (duration_hours * 3600), "nanos": nanos},
    )

    all_results = []
    
    for metric_type in metric_types:
        filter_str = f'metric.type = "{metric_type}"'
        if label_filter:
            for k, v in label_filter.items():
                filter_str += f' AND metric.labels.{k} = "{v}"'
                
        try:
            pages = client.list_time_series(
                request={
                    "name": project_name,
                    "filter": filter_str,
                    "interval": interval,
                    "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
                }
            )
            
            for series in pages:
                labels = {**series.resource.labels, **series.metric.labels}
                series_model_id = (labels.get("base_model_id") or 
                                  labels.get("model_id") or 
                                  labels.get("base_model") or
                                  labels.get("model_user_id"))
                
                if not series_model_id:
                    continue
                    
                norm_series_model_id = normalize_model_id(series_model_id)
                
                # Verify model ID
                if model_id and normalize_model_id(model_id) != norm_series_model_id:
                    continue

                for point in series.points:
                    all_results.append({
                        "timestamp": point.interval.start_time,
                        "value": point.value.double_value or point.value.int64_value
                    })
        except Exception as e:
            print(f"Warning: Failed to fetch {metric_type}: {e}")

    if not all_results:
        return pd.DataFrame()

    df = pd.DataFrame(all_results)
    df = df.groupby("timestamp")["value"].sum().reset_index()
    return df

def get_rpm_and_429s(project_id: str, model_id: str, hours: int = 24):
    """Fetches RPM counts and 429 error counts."""
    rpm_df = fetch_metrics(project_id, model_id, RPM_METRICS, hours)
    error_df = fetch_metrics(project_id, model_id, EXCEEDED_METRICS, hours)
    
    if error_df.empty:
        if not rpm_df.empty:
            rpm_df["error_count"] = 0
            return rpm_df
        return pd.DataFrame()
    
    # Merge and handle missing timestamps
    if rpm_df.empty:
        error_df.rename(columns={"value": "error_count"}, inplace=True)
        error_df["value"] = 0
        return error_df
        
    merged = pd.merge(rpm_df, error_df, on="timestamp", how="outer", suffixes=("", "_err")).fillna(0)
    merged.rename(columns={"value_err": "error_count"}, inplace=True)
    return merged

def get_error_counts(project_id: str, model_id: str, hours: int = 24):
    """Fetches 429 error counts using 'exceeded' metrics."""
    return fetch_metrics(project_id, model_id, EXCEEDED_METRICS, hours)

def get_token_counts(project_id: str, model_id: str, hours: int = 24):
    """Fetches total token counts using vetted metrics."""
    return fetch_metrics(project_id, model_id, TPM_METRICS, hours)

def get_token_breakdown(project_id: str, model_id: str, hours: int = 24):
    """
    Fetches input and output tokens separately for accurate GSU burndown calculation.
    Supports both legacy Gemini metrics and newer Claude publisher metrics.
    """
    # 1. Try Publisher Token Count (Claude style)
    input_df = fetch_metrics(project_id, model_id, ["aiplatform.googleapis.com/publisher/online_serving/token_count"], hours, label_filter={"type": "input"})
    output_df = fetch_metrics(project_id, model_id, ["aiplatform.googleapis.com/publisher/online_serving/token_count"], hours, label_filter={"type": "output"})
    
    # 2. Add input-only cache metrics if present (also for Claude)
    cache_read_df = fetch_metrics(project_id, model_id, ["aiplatform.googleapis.com/publisher/online_serving/token_count"], hours, label_filter={"type": "cache_read_input"})
    if not cache_read_df.empty:
        if input_df.empty:
            input_df = cache_read_df
        else:
            input_df = pd.concat([input_df, cache_read_df]).groupby("timestamp")["value"].sum().reset_index()

    # 3. Fallback to Gemini/Quota metrics if still empty
    if input_df.empty:
        input_df = fetch_metrics(project_id, model_id, INPUT_TOKEN_METRICS, hours)
    if output_df.empty:
        output_df = fetch_metrics(project_id, model_id, OUTPUT_TOKEN_METRICS, hours)
    
    return input_df, output_df
