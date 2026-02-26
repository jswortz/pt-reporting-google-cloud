from google.cloud import monitoring_v3

def get_metric_info(project_id, metric_type):
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    # We have to list and find the descriptor
    request = monitoring_v3.ListMetricDescriptorsRequest(
        name=project_name,
        filter=f'metric.type = "{metric_type}"'
    )
    for descriptor in client.list_metric_descriptors(request=request):
        print(f"Metric: {descriptor.type}")
        print(f"  Kind: {descriptor.metric_kind}")
        print(f"  Value Type: {descriptor.value_type}")
        print(f"  Unit: {descriptor.unit}")
        print(f"  Labels: {[l.key for l in descriptor.labels]}")

if __name__ == "__main__":
    import sys
    project_id = sys.argv[1] if len(sys.argv) > 1 else "wortz-project-352116"
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    # List all descriptors starting with aiplatform.googleapis.com
    request = monitoring_v3.ListMetricDescriptorsRequest(
        name=project_name,
        filter='metric.type = starts_with("aiplatform.googleapis.com/publisher")'
    )
    for descriptor in client.list_metric_descriptors(request=request):
        print(f"Metric: {descriptor.type}")
        print(f"  Kind: {descriptor.metric_kind}")
        print(f"  Value Type: {descriptor.value_type}")
        print(f"  Unit: {descriptor.unit}")
        print(f"  Labels: {[l.key for l in descriptor.labels]}")
        print("-" * 20)
