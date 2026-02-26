from google.adk.apps import App
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from . import visualizer
from . import metrics_util
from . import analyzer
import json
import os

async def query_metrics(tool_context: ToolContext, project_id: str, model_id: str = "gemini-1.5-pro"):
    """
    Queries Cloud Monitoring for RPM and TPM metrics for a specific project and model.
    Use 'mock-project' as project_id for a demonstration with simulated data.
    """
    if project_id == "mock-project":
        from . import mock_data
        rpm_df, tpm_df = mock_data.generate_mock_data(spiky=True)
    else:
        rpm_df = metrics_util.get_rpm_and_429s(project_id, model_id)
        tpm_df = metrics_util.get_token_counts(project_id, model_id)
    
    analysis = analyzer.analyze_utilization(rpm_df, tpm_df, model_id)
    
    return json.dumps(analysis, indent=2)

async def generate_capacity_report(tool_context: ToolContext, project_id: str, model_id: str = "gemini-1.5-pro"):
    """
    Generates a comprehensive capacity planning report with recommendations and charts.
    Use 'mock-project' as project_id for a demonstration with simulated data.
    """
    if project_id == "mock-project":
        from . import mock_data
        rpm_df, tpm_df = mock_data.generate_mock_data(spiky=True)
    else:
        rpm_df = metrics_util.get_rpm_and_429s(project_id, model_id)
        tpm_df = metrics_util.get_token_counts(project_id, model_id)
    
    analysis = analyzer.analyze_utilization(rpm_df, tpm_df, model_id)
    
    # Generate charts
    rpm_path, tpm_path = visualizer.create_utilization_charts(rpm_df, tpm_df, project_id, model_id)
    
    report = f"""
# PT Capacity Planning Report
- **Project ID**: {project_id}
- **Model**: {model_id}
- **Peak RPM**: {analysis.get('peak_rpm', 0):.2f}
- **Peak TPM**: {analysis.get('peak_tpm', 0):.2f}
- **Strategy**: {analysis.get('strategy', 'Unknown')}
- **Spikiness Ratio**: {analysis.get('spikiness_ratio', 0):.2f}

## Recommendation
> [!IMPORTANT]
> {analysis.get('recommendation', 'N/A')}

## GSU Analysis
The analysis suggests you need **{analysis.get('required_gsus', 0)} GSUs** to cover your peak utilization.

---
*Charts generated: {rpm_path}, {tpm_path}*
    """
    return report

# Create Agent with tools
agent = Agent(
    name="pt_opportunity_reporter",
    instruction="""You are a PT Opportunity Reporter & Capacity Planning Agent for Vertex AI Provisioned Throughput.
    Your goal is to help users understand their utilization patterns and recommend GSUs for Provisioned Throughput.
    
    You have tools to:
    1. Query metrics for RPM/TPM and 429 errors.
    2. Generate a comprehensive capacity report with recommendations.
    
    When a user provides a project ID, start by querying the metrics. Use 'mock-project' for demonstration purposes.
    """,
    tools=[query_metrics, generate_capacity_report]
)

# Create App
app = App(name="pt_opportunity_reporter", root_agent=agent)

if __name__ == "__main__":
    # adk run/web will use the 'app' instance directly.
    pass
