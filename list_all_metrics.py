from google.cloud import monitoring_v3

def list_all_metrics(project_id):
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    metrics = []
    for descriptor in client.list_metric_descriptors(name=project_name):
        metrics.append(descriptor.name)
    
    with open("current_metrics.txt", "w") as f:
        for m in sorted(metrics):
            f.write(f"{m}\n")
    print(f"Listed {len(metrics)} metrics in current_metrics.txt")

if __name__ == "__main__":
    import sys
    project_id = sys.argv[1] if len(sys.argv) > 1 else "wortz-project-352116"
    list_all_metrics(project_id)
