import argparse
import os
import sys
import pandas as pd
from pt_opportunity_reporter import metrics_util, analyzer, visualizer, pdf_generator

def main():
    parser = argparse.ArgumentParser(description="Vertex AI PT Opportunity Reporter & Capacity Planner")
    parser.add_argument("--project", required=True, help="GCP Project ID (use 'mock-project' for demo)")
    parser.add_argument("--model", help="Model ID (leave blank to scan project for all active models)")
    parser.add_argument("--days", type=int, default=14, help="Lookback duration in days (default: 14)")
    parser.add_argument("--output", default="executive_capacity_report.pdf", help="Output PDF filename")
    parser.add_argument("--mock", action="store_true", help="Force mock data regardless of project ID")

    args = parser.parse_args()
    hours = args.days * 24

    print(f"--- PT Capacity Planner: Ralph Loop Mode ---")
    print(f"Project: {args.project}")
    print(f"Window:  {args.days} days ({hours} hours)")
    print(f"Output:  {args.output}")
    print(f"---------------------------------------------")

    # 1. Discovery
    model_list = []
    if args.project == "mock-project" or args.mock:
        model_list = ["gemini-1.5-pro", "gemini-1.5-flash", "claude-3-5-sonnet"]
        print(f"Mock discovery: {model_list}")
    elif args.model:
        model_list = [args.model]
        print(f"Using specified model: {args.model}")
    else:
        print("Scanning project for active models...")
        model_list = metrics_util.list_active_models(args.project, duration_hours=hours)
        if not model_list:
            print("No active models discovered via metrics. Try specifying a model with --model.")
            sys.exit(0)
        print(f"Discovered active models: {model_list}")

    all_analyses = []
    model_charts = {}

    # 2. Iterative Processing (The Ralph Loop Core)
    for model_id in model_list:
        print(f"\nProcessing model: {model_id}")
        
        # 2a. Data Ingestion
        if args.project == "mock-project" or args.mock:
            from pt_opportunity_reporter import mock_data
            # Vary spikiness for different mock models
            spiky = (model_id == "gemini-1.5-flash")
            rpm_df, tpm_df = mock_data.generate_mock_data(hours=hours, spiky=spiky)
        else:
            print(f"  Fetching metrics...")
            rpm_df = metrics_util.get_rpm_and_429s(args.project, model_id, hours)
            tpm_df = metrics_util.get_token_counts(args.project, model_id, hours)

        if rpm_df.empty or tpm_df.empty:
            print(f"  Skipping {model_id}: No data points found.")
            continue

        # 2b. Analysis
        print(f"  Analyzing patterns...")
        analysis = analyzer.analyze_utilization(rpm_df, tpm_df, model_id)
        analysis['project_id'] = args.project
        analysis['model_id'] = model_id
        all_analyses.append(analysis)

        # 2c. Visualization
        print(f"  Generating charts...")
        rpm_chart_path, tpm_chart_path = visualizer.create_utilization_charts(
            rpm_df, tpm_df, args.project, model_id
        )
        model_charts[model_id] = (rpm_chart_path, tpm_chart_path)

    if not all_analyses:
        print("\nError: No valid data found for any models. Report generation cancelled.")
        sys.exit(1)

    # 3. Consolidated Report Generation
    print(f"\nFinalizing Executive PDF report: {args.output}...")
    pdf_generator.generate_pdf_report(
        args.project, all_analyses, model_charts, args.output
    )

    print(f"---------------------------------------------")
    print(f"Success! Executive report saved to {os.path.abspath(args.output)}")
    print(f"Models covered: {len(all_analyses)}")

if __name__ == "__main__":
    main()
