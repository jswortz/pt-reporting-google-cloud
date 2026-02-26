from pt_opportunity_reporter import metrics_util
import sys

project_id = sys.argv[1] if len(sys.argv) > 1 else "wortz-project-352116"
days = 14
print(f"Testing list_active_models for project {project_id} over {days} days...")
models = metrics_util.list_active_models(project_id, duration_hours=days * 24)
print(f"Discovered models: {models}")
