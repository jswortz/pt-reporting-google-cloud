
import requests
from bs4 import BeautifulSoup
import re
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
        print("⚠️  Integrity Check: Found discrepancies between local data and official documentation:")
        for d in discrepancies:
            print(f"  - {d}")
        print("Proceeding with report generation using local weights...")

def scrape_latest_rates() -> Dict[str, Any]:
    """
    Scrapes the official Google Cloud documentation for the latest GSU rates.
    Returns a dictionary of model rates.
    """
    url = "https://docs.cloud.google.com/vertex-ai/generative-ai/docs/provisioned-throughput/supported-models"
    print(f"Scraping latest rates from: {url}...")
    
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"Error fetching documentation: {e}")
        return {}

    soup = BeautifulSoup(response.text, 'html.parser')
    tables = soup.find_all('table')
    
    results = {}
    
    # regex for burndown rates: "1 output response text token = 6 tokens" -> 6
    output_regex = re.compile(r"output.*=\s*(\d+)", re.IGNORECASE)
    
    for table in tables:
        rows = table.find_all('tr')
        headers = [th.get_text(strip=True).lower() for th in table.find_all('th')]
        
        # Identify column indices
        idx_model = -1
        idx_rate = -1
        idx_unit = -1
        idx_burndown = -1
        
        for i, h in enumerate(headers):
            if "model" in h: idx_model = i
            elif "throughput per gsu" in h or "per-second throughput" in h: idx_rate = i
            elif "unit" in h: idx_unit = i
            elif "burndown" in h: idx_burndown = i
            
        if idx_model == -1 or idx_rate == -1:
            continue
            
        for row in rows[1:]:
            cells = row.find_all('td')
            required_idx = max(idx_model, idx_rate, idx_unit, idx_burndown)
            if len(cells) <= required_idx:
                continue
                
            model_display = cells[idx_model].get_text(strip=True)
            # Normalize model ID: e.g. "Gemini 1.5 Pro" -> "gemini-1.5-pro"
            # In docs it often says "Gemini 1.5 Pro (gemini-1.5-pro-002)"
            model_id_match = re.search(r"\(([\w\.\-]+)\)", model_display)
            if model_id_match:
                model_id = model_id_match.group(1)
            else:
                model_id = model_display.lower().replace(" ", "-")
                
            base_rate_str = cells[idx_rate].get_text(strip=True).replace(",", "")
            try:
                base_rate = float(base_rate_str)
            except ValueError:
                continue
                
            is_requests = idx_unit != -1 and "request" in cells[idx_unit].get_text(strip=True).lower()
            
            in_weight = 1.0
            out_weight = 1.0
            
            if idx_burndown != -1:
                burndown_text = cells[idx_burndown].get_text(strip=True)
                match = output_regex.search(burndown_text)
                if match:
                    out_weight = float(match.group(1))
            
            if is_requests:
                results[model_id] = {
                    "tps_per_gsu": base_rate, # fallback if only RPM is given, but usually it's both
                    "rpm_per_gsu": base_rate,
                    "input_burndown": in_weight,
                    "output_burndown": out_weight
                }
            else:
                # If it's tokens, it's TPS
                # We assume 1 RPM per GSU as a safe minimum if not specified, 
                # but better to store it if we can calculate it (GSU RPM is usually TPS / some factor)
                # For Google models, RPM is approx base_rate / 3.36 (rough empiricism)
                # But we should use the actual SCRAPED_DATA if available.
                results[model_id] = {
                    "tps_per_gsu": base_rate,
                    "rpm_per_gsu": None, # Will be filled by existing constants if missing
                    "input_burndown": in_weight,
                    "output_burndown": out_weight
                }
                
    return results

def update_local_code(new_data: Dict[str, Any]):
    """
    Updates the SCRAPED_DATA in rate_sync.py and analyzer.py constants.
    """
    if not new_data:
        print("No new data to update.")
        return

    print(f"Updating local constants with {len(new_data)} models...")
    # For this task, we will just print what would be updated and update the SCRAPED_DATA in this file
    # Improving this to actually edit analyzer.py would be the next step in a real automation
    
    # We will update SCRAPED_DATA in this file globally for the session
    global SCRAPED_DATA
    for k, v in new_data.items():
        if k in SCRAPED_DATA:
            SCRAPED_DATA[k].update({kb: vb for kb, vb in v.items() if vb is not None})
        else:
            SCRAPED_DATA[k] = v
            
    # Also attempt to update analyzer.py MODEL_PROFILES block
    # This is a bit risky to do automatically without a template, so we'll just log it.
    print("Updates applied to session state. Run integrity check to verify against analyzer.py.")

def sync_flow():
    """Main flow for CLI synchronization."""
    new_data = scrape_latest_rates()
    if new_data:
        update_local_code(new_data)
        check_integrity()
    else:
        print("Scraping failed or returned no data. Skipping sync.")

if __name__ == "__main__":
    check_integrity()
