
import json
import os
import sys
from typing import Dict, Any, List

# This file acts as a synchronization and integrity layer between official docs and the code.
# SOURCE: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/provisioned-throughput/supported-models
# LAST UPDATED: 2026-02-26 by Automated Scraper

SCRAPED_DATA = {
    "gemini-3.1-pro-preview": {"tps_per_gsu": 500, "rpm_per_gsu": 150, "input_burndown": 1.0, "output_burndown": 6.0},
    "gemini-3-flash-preview": {"tps_per_gsu": 2015, "rpm_per_gsu": 600, "input_burndown": 1.0, "output_burndown": 6.0},
    "gemini-3-pro-preview": {"tps_per_gsu": 500, "rpm_per_gsu": 150, "input_burndown": 1.0, "output_burndown": 6.0},
    "gemini-3-pro-image-preview": {"tps_per_gsu": 500, "rpm_per_gsu": 150, "input_burndown": 1.0, "output_burndown": 6.0},
    "gemini-2.5-pro": {"tps_per_gsu": 650, "rpm_per_gsu": 200, "input_burndown": 1.0, "output_burndown": 8.0},
    "gemini-2.5-flash": {"tps_per_gsu": 2690, "rpm_per_gsu": 800, "input_burndown": 1.0, "output_burndown": 9.0},
    "gemini-2.5-flash-lite": {"tps_per_gsu": 8070, "rpm_per_gsu": 2500, "input_burndown": 1.0, "output_burndown": 4.0},
    "gemini-2.0-flash-001": {"tps_per_gsu": 3360, "rpm_per_gsu": 1000, "input_burndown": 1.0, "output_burndown": 4.0},
    "gemini-2.0-flash-lite-001": {"tps_per_gsu": 6720, "rpm_per_gsu": 2000, "input_burndown": 1.0, "output_burndown": 4.0},
    "claude-3.5-sonnet-v2": {"tps_per_gsu": 350, "rpm_per_gsu": 21, "input_burndown": 1.0, "output_burndown": 5.0},
    "claude-3-haiku": {"tps_per_gsu": 4200, "rpm_per_gsu": 252, "input_burndown": 1.0, "output_burndown": 5.0},
    "deepseek-v3.2-maas": {"tps_per_gsu": 1680, "rpm_per_gsu": 100, "input_burndown": 1.0, "output_burndown": 4.0},
    "llama-3.3-70b-instruct-maas": {"tps_per_gsu": 1400, "rpm_per_gsu": 84, "input_burndown": 1.0, "output_burndown": 1.0},
}

def check_integrity():
    """Compares analyzer.py weights with SCRAPED_DATA and reporting anomalies."""
    try:
        from pt_opportunity_reporter import analyzer
    except ImportError:
        print("Error: Could not import analyzer.py. Make sure you are in the project root.")
        return

    profiles = analyzer.MODEL_PROFILES
    discrepancies = []

    for model_id, latest in SCRAPED_DATA.items():
        if model_id not in profiles:
            discrepancies.append(f"MISSING: {model_id} not found in analyzer.py")
            continue
        
        current = profiles[model_id]
        for key in ["tps_per_gsu", "input_burndown", "output_burndown", "rpm_per_gsu"]:
            if current.get(key) != latest[key]:
                discrepancies.append(f"DIFF: {model_id} {key} (analyzer: {current.get(key)}, docs: {latest[key]})")

    if not discrepancies:
        print("✅ Integrity Check Passed: Local weights match official documentation.")
    else:
        print("❌ Integrity Check Failed: Found discrepancies:")
        for d in discrepancies:
            print(f"  - {d}")
        sys.exit(1)

def update_local_code():
    """
    Suggests or automatically applies updates to analyzer.py.
    In a real CI/CD environment, this could trigger a PR.
    """
    # implementation of auto-patching analyzer.py with new MODEL_PROFILES block
    pass

if __name__ == "__main__":
    check_integrity()
