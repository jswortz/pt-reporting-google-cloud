# PT Opportunity Reporter - Vertex AI

A specialized CLI tool for analyzing Vertex AI model usage pattern and identifying cost-saving opportunities through Provisioned Throughput (PT).

## Motivation
Provisioned Throughput (PT) on Vertex AI provides predictable performance and lower costs for steady-state workloads. However, determining the correct number of GSUs (Global Service Units) can be complex. This tool automates the analysis of Cloud Monitoring metrics to provide data-driven capacity recommendations.

## Scope
- **Analysis**: Calculates required GSUs based on peak RPM (Requests Per Minute) and TPM (Tokens Per Minute).
- **Bottle-neck Identification**: Identifies whether a workload is RPM or TPM constrained.
- **ROI Scoring**: Prioritizes models for PT adoption based on usage density and volume.
- **Reporting**: Generates executive-level PDF reports with visualization of utilization patterns.

*Note: This tool provides recommendations only. It does not automatically provision or delete capacity.*

### Prerequisites

- `uv` (for dependency management)
- `gcloud` CLI installed and authenticated:
  ```bash
  gcloud auth login
  gcloud auth application-default login
  ```

#### IAM Roles
The authenticated principal must have the following IAM roles on the target project(s):
- **Monitoring Viewer** (`roles/monitoring.viewer`): Required to fetch usage and quota metrics.
- **Vertex AI Viewer** (`roles/aiplatform.viewer`): Recommended for visibility into model resources.

### Steps

```bash
uv sync

# Install as a CLI tool (optional)
uv tool install .
```

## Usage

### CLI
The primary command is `pt-reporter` (or `python3 -m pt_opportunity_reporter.capacity_reporter`).

```bash
# Basic usage: Scan project for active models and generate a report
pt-reporter --project YOUR_PROJECT_ID

# Analyze a specific model
pt-reporter --project YOUR_PROJECT_ID --model gemini-1.5-pro

# Customize lookback window (days) and output file
pt-reporter --project YOUR_PROJECT_ID --days 30 --output monthly_report.pdf
```

### Technical Details
For details on calculation logic, GSU weights, and project structure, see [TECHNICAL_DOCS.md](TECHNICAL_DOCS.md).
