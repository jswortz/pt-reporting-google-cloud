# PT Opportunity Reporter - Technical Documentation

## Overview
The PT Opportunity Reporter is a tool designed to analyze Vertex AI model usage and identify opportunities for cost saving and performance optimization by switching to Provisioned Throughput (PT).

## CLI Usage
The primary entry point is `capacity_reporter.py`.

```bash
# Basic usage (scans project for all active models)
python3 capacity_reporter.py --project YOUR_PROJECT_ID

# Analyze a specific model
python3 capacity_reporter.py --project YOUR_PROJECT_ID --model gemini-1.5-pro

# Specify lookback duration (default is 14 days)
python3 capacity_reporter.py --project YOUR_PROJECT_ID --days 30

# Specify output filename
python3 capacity_reporter.py --project YOUR_PROJECT_ID --output my_report.pdf

### CLI Arguments
| Flag | Description | Default |
|------|-------------|---------|
| `--project` | **(Required)** Google Cloud Project ID. | - |
| `--model` | Specific model ID to analyze. | Scans project |
| `--days` | Lookback duration in days. | 14 |
| `--output` | Target filename for PDF report. | executive_capacity.pdf |
| `--scrape-pt-data` | **Sync weight constants** by scraping official Google documentation before analysis. | False |

## Calculation Logic

The tool calculates Provisioned Throughput (PT) requirements based on the **Global Service Unit (GSU)** model.

### 1. Metric Aggregation
We fetch:
- **RPM (Requests Per Minute)**: Peak usage over the window.
- **TPM (Tokens Per Minute)**: Peak input + output token usage.

### 2. GSU Conversion
Calculations account for distinct burndown rates for input and output tokens.
- **Formulas**:
    - `Throughput (TPS) = (Peak_Input_TPM * Input_Burndown + Peak_Output_TPM * Output_Burndown) / 60`
    - `GSU_from_TPM = Throughput / TPS_per_GSU`
    - `GSU_from_RPM = Peak_RPM / RPM_per_GSU`
- **Final Requirement**: `Required_GSUs = ceil(max(GSU_from_TPM, GSU_from_RPM))`

### 3. Bottleneck Identification & 429 Errors
The tool identifies whether TPM or RPM is the limiting factor. It also tracks **429 (Quota Exceeded) Errors** to prioritize models experiencing active capacity constraints.

If 429 errors are detected:
- The strategy is marked as **Critical Blockage**.
- Recommendation is escalated to **URGENT**, advising immediate GSU purchase.
- Charts include a secondary axis showing 429 error counts over time.

## Model Reference (Latest GSU Weights)
Model weights and GSU conversion rates are sourced from the [official Provisioned Throughput documentation](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/provisioned-throughput/supported-models).

| Model Category | Model ID | TPS/GSU | RPM/GSU | Input Burndown | Output Burndown |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google** | gemini-2.0-flash-001 | 3360 | 1000 | 1.0 | 4.0 |
| | gemini-2.5-pro | 650 | 200 | 1.0 | 8.0 |
| | gemini-3.1-pro-preview | 500 | 150 | 1.0 | 6.0 |
| **Partner** | claude-3.5-sonnet-v2 | 350 | 21 | 1.0 | 5.0 |
| | claude-3-haiku | 4200 | 252 | 1.0 | 5.0 |
| **Open** | deepseek-v3.2-maas | 1680 | 100 | 1.0 | 4.0 |
| | llama-3.3-70b-instruct | 1400 | 84 | 1.0 | 1.0 |

*Note: For models with tiered burndown rates (e.g. Gemini 2.5 Pro at >200k tokens), these calculations assume the base tier (<=200k tokens) consumption.*

> [!NOTE]
> For models with tiered burndown rates (e.g., Gemini 3.1 Pro), the tool currently uses the base rate (<= 200k tokens) for GSU projections.

## Directory Structure
- `capacity_reporter.py`: CLI entry point and orchestration.
- `pt_opportunity_reporter/`:
    - `analyzer.py`: GSU constants and utilization math.
    - `metrics_util.py`: Dynamic model discovery and Cloud Monitoring data fetching.
    - `pdf_generator.py`: PDF report styling and layout.

## Authentication & Permissions

The PT Opportunity Reporter interacts with Google Cloud Monitoring to retrieve usage metrics.

### Required Permissions
The following specific permission is required for metric data retrieval:
- `monitoring.timeSeries.list`: Allows the tool to query the `aiplatform.googleapis.com` metric namespace.

### Recommended IAM Roles
- **Monitoring Viewer** (`roles/monitoring.viewer`): The simplest way to grant necessary read-only access to monitoring data.
- **Vertex AI Viewer** (`roles/aiplatform.viewer`): Strongly recommended to ensure the tool can consistently identify and metadata-tag model usage patterns across the project.
## Synchronization & Integrity
To ensure model weights remain accurate as Vertex AI evolves, the tool includes a synchronization and integrity checking mechanism.

### Integrity Checker
Run the following command to verify that local `analyzer.py` constants match the latest verified source of truth:
```bash
python3 -m pt_opportunity_reporter.rate_sync
```

### Data Freshness & Scraper Source
The GSU weights and burndown rates are periodically synchronized from the [Official Vertex AI Provisioned Throughput Models Table](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/provisioned-throughput/supported-models).

To ensure data freshness:
1.  **Manual Check**: Run `rate_sync.py`. It compares current code against `SCRAPED_DATA` (updated regularly by maintainers).
2.  **Automated Scraping**: An automated scraping utility (using Playwright) can be run to fetch the latest tables from the documentation. The scraper parses the HTML tables, extracts weighted TPS/RPM and burndown values, and updates the `SCRAPED_DATA` dictionary in `rate_sync.py`.
3.  **CI/CD Integration**: The `rate_sync.py` script is designed to return a non-zero exit code if discrepancies are found, making it ideal for pre-deployment checks.

This ensures the reporter never provides stale recommendations based on deprecated weights.
