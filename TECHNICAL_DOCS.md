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

```

## Calculation Logic

The tool calculates Provisioned Throughput (PT) requirements based on the **Global Service Unit (GSU)** model.

### 1. Metric Aggregation
We fetch:
- **RPM (Requests Per Minute)**: Peak usage over the window.
- **TPM (Tokens Per Minute)**: Peak input + output token usage.

### 2. GSU Conversion
Different models have different weights for RPM and TPM.
- **Weights**: Each model has a predefined `GSU_PER_RPM` and `GSU_PER_1K_TPM` constant.
- **Calculations**:
    - `GSU_from_RPM = Peak_RPM * GSU_PER_RPM`
    - `GSU_from_TPM = (Peak_TPM / 1000) * GSU_PER_1K_TPM`

### 3. Bottleneck Identification
The required PT is the **maximum** of the RPM-based GSU and the TPM-based GSU.
- If `GSU_from_RPM > GSU_from_TPM`, the model is **RPM-constrained**.
- If `GSU_from_TPM > GSU_from_RPM`, the model is **TPM-constrained**.

### 4. ROI Scoring
A simple ROI score (0-100) is calculated based on:
- **Usage Density**: How consistently the model is used.
- **Peak Volume**: Higher volume models are better candidates for PT.
- **Error Rates**: Models seeing 429 errors are prioritized for capacity planning.

## Directory Structure
- `capacity_reporter.py`: CLI entry point and orchestration.
- `pt_opportunity_reporter/`:
    - `analyzer.py`: GSU constants and utilization math.
    - `metrics_util.py`: Dynamic model discovery and Cloud Monitoring data fetching.
    - `pdf_generator.py`: PDF report styling and layout.
    - `visualizer.py`: Chart generation using Matplotlib.
