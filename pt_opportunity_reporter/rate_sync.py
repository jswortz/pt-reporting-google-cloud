import re
import json
import math
from typing import Dict, Any, List

# This tool would ideally scrape the documentation live.
# Since we already extracted the data via browser subagent, 
# this implementation provides a structured way to manage the 'source of truth'.

LATEST_DOC_RATES = {
    # Google Models
    "gemini-2.0-flash-001": {
        "tps_per_gsu": 3360, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 1000,
    },
    "gemini-2.0-flash-lite-001": {
        "tps_per_gsu": 6720, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 2000,
    },
    "gemini-2.5-pro": {
        "tps_per_gsu": 650, "input_burndown": 1.0, "output_burndown": 8.0, "rpm_per_gsu": 200,
    },
    "gemini-2.5-flash": {
        "tps_per_gsu": 2690, "input_burndown": 1.0, "output_burndown": 9.0, "rpm_per_gsu": 800,
    },
    "gemini-2.5-flash-lite": {
        "tps_per_gsu": 8070, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 2500,
    },
    "gemini-3-flash-preview": {
        "tps_per_gsu": 2015, "input_burndown": 1.0, "output_burndown": 6.0, "rpm_per_gsu": 600,
    },
    "gemini-3-pro-preview": {
        "tps_per_gsu": 500, "input_burndown": 1.0, "output_burndown": 6.0, "rpm_per_gsu": 150,
    },
    "gemini-3.1-pro-preview": {
        "tps_per_gsu": 500, "input_burndown": 1.0, "output_burndown": 6.0, "rpm_per_gsu": 150,
    },
    "gemini-3-pro-image-preview": {
        "tps_per_gsu": 500, "input_burndown": 1.0, "output_burndown": 6.0, "rpm_per_gsu": 150,
    },

    # Partner Models (Anthropic Claude)
    "claude-4.6-sonnet": {
        "tps_per_gsu": 350, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 21,
    },
    "claude-4.6-opus": {
        "tps_per_gsu": 210, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 12,
    },
    "claude-4.5-sonnet": {
        "tps_per_gsu": 350, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 21,
    },
    "claude-4.5-opus": {
        "tps_per_gsu": 210, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 12,
    },
    "claude-4.5-haiku": {
        "tps_per_gsu": 1050, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 63,
    },
    "claude-4.1-opus": {
        "tps_per_gsu": 70, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 4,
    },
    "claude-4-sonnet": {
        "tps_per_gsu": 350, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 21,
    },
    "claude-4-opus": {
        "tps_per_gsu": 70, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 4,
    },
    "claude-3.7-sonnet": {
        "tps_per_gsu": 350, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 21,
    },
    "claude-3.5-sonnet-v2": {
        "tps_per_gsu": 350, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 21,
    },
    "claude-3.5-haiku": {
        "tps_per_gsu": 2000, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 120,
    },
    "claude-3-opus": {
        "tps_per_gsu": 70, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 4,
    },
    "claude-3-haiku": {
        "tps_per_gsu": 4200, "input_burndown": 1.0, "output_burndown": 5.0, "rpm_per_gsu": 252,
    },

    # Open Models (MaaS)
    "deepseek-ocr-maas": {
        "tps_per_gsu": 3360, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 200,
    },
    "deepseek-v3.2-maas": {
        "tps_per_gsu": 1680, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 100,
    },
    "kimi-k2-thinking-maas": {
        "tps_per_gsu": 1680, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 100,
    },
    "llama-3.3-70b-instruct-maas": {
        "tps_per_gsu": 1400, "input_burndown": 1.0, "output_burndown": 1.0, "rpm_per_gsu": 84,
    },
    "llama-4-maverick-17b-128e-instruct-maas": {
        "tps_per_gsu": 2800, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 168,
    },
    "llama-4-scout-17b-16e-instruct-maas": {
        "tps_per_gsu": 4035, "input_burndown": 1.0, "output_burndown": 3.0, "rpm_per_gsu": 242,
    },
    "minimax-m2-maas": {
        "tps_per_gsu": 3360, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 200,
    },
    "gpt-oss-120b-maas": {
        "tps_per_gsu": 11205, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 672,
    },
    "gpt-oss-20b-maas": {
        "tps_per_gsu": 14405, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 864,
    },
    "qwen3-235b-a22b-instruct-2507-maas": {
        "tps_per_gsu": 4035, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 242,
    },
    "qwen3-coder-480b-a35b-instruct-maas": {
        "tps_per_gsu": 1010, "input_burndown": 1.0, "output_burndown": 4.0, "rpm_per_gsu": 60,
    },
    "qwen3-next-80b-a3b-instruct-maas": {
        "tps_per_gsu": 6725, "input_burndown": 1.0, "output_burndown": 8.0, "rpm_per_gsu": 403,
    },
    "qwen3-next-80b-a3b-thinking-maas": {
        "tps_per_gsu": 6725, "input_burndown": 1.0, "output_burndown": 8.0, "rpm_per_gsu": 403,
    },
}

# Mapping for older names to ensure coverage
MODEL_ALIASES = {
    "gemini-1.5-pro": "gemini-2.5-pro",
    "gemini-1.5-flash": "gemini-2.0-flash-001",
    "gemini-2.0-flash-lite": "gemini-2.0-flash-lite-001",
    "gemini-3.1-pro": "gemini-3.1-pro-preview",
    "gemini-3-pro": "gemini-3-pro-preview",
    "gemini-3-flash": "gemini-3-flash-preview",
    "gemini-3-pro-image": "gemini-3-pro-image-preview",
    "claude-3-5-sonnet-20241022": "claude-3-5-sonnet-v2",
}

def check_discrepancies(current_profiles: Dict[str, Any]) -> List[str]:
    """Compares current codes profiles with the latest doc rates."""
    discrepancies = []
    for model, latest in LATEST_DOC_RATES.items():
        if model not in current_profiles:
            discrepancies.append(f"MISSING: Model {model} is in docs but not in analyzer.py")
            continue
        
        current = current_profiles[model]
        for key in ["tps_per_gsu", "input_burndown", "output_burndown", "rpm_per_gsu"]:
            if current.get(key) != latest[key]:
                discrepancies.append(f"UPDATE: {model} {key} reflects {current.get(key)} in code, but docs say {latest[key]}")
    
    return discrepancies

def generate_profile_code() -> str:
    """Generates the Python code block for MODEL_PROFILES."""
    profiles_str = "MODEL_PROFILES = {\n"
    for model, profile in LATEST_DOC_RATES.items():
        profiles_str += f"    \"{model}\": {{\n"
        profiles_str += f"        \"tps_per_gsu\": {profile['tps_per_gsu']},\n"
        profiles_str += f"        \"input_burndown\": {profile['input_burndown']},\n"
        profiles_str += f"        \"output_burndown\": {profile['output_burndown']},\n"
        profiles_str += f"        \"rpm_per_gsu\": {profile['rpm_per_gsu']},\n"
        profiles_str += "    },\n"
    profiles_str += "}"
    return profiles_str

if __name__ == "__main__":
    from pt_opportunity_reporter import analyzer
    
    print("Cloud GSU Rate Integrity Checker")
    print("================================")
    
    diffs = check_discrepancies(analyzer.MODEL_PROFILES)
    if not diffs:
        print("Everything is up to date!")
    else:
        print(f"Found {len(diffs)} discrepancies:")
        for d in diffs:
            print(f" - {d}")
        
        print("\nSuggested Update for analyzer.py:")
        print(generate_profile_code())
