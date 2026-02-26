import math

# Representative values for GSU calculation (Simplified for demonstration)
# In reality, these are model-specific constants provided by Google.
MODEL_CONSTANTS = {
    "gemini-1.5-pro": {
        "tpm_per_gsu": 100000,  # 100k TPM per GSU
        "rpm_per_gsu": 100,     # 100 RPM per GSU
    },
    "gemini-1.5-flash": {
        "tpm_per_gsu": 1000000, # 1M TPM per GSU
        "rpm_per_gsu": 1000,    # 1000 RPM per GSU
    },
    "claude-3-5-sonnet": {
        "tpm_per_gsu": 200000,
        "rpm_per_gsu": 200,
    },
    "claude-3-5-sonnet-v2": {
        "tpm_per_gsu": 200000,
        "rpm_per_gsu": 200,
    },
    "claude-3-5-haiku": {
        "tpm_per_gsu": 500000,
        "rpm_per_gsu": 500,
    },
    "anthropic-claude-3-5-haiku": {
        "tpm_per_gsu": 500000,
        "rpm_per_gsu": 500,
    },
    "claude-3-opus": {
        "tpm_per_gsu": 50000,
        "rpm_per_gsu": 50,
    },
    "claude-3-haiku": {
        "tpm_per_gsu": 500000,
        "rpm_per_gsu": 500,
    }
}

def calculate_required_gsus(peak_tpm, peak_rpm, model_id):
    """
    Calculates the number of GSUs required based on peak consumption.
    """
    constants = MODEL_CONSTANTS.get(model_id, MODEL_CONSTANTS["gemini-1.5-pro"])
    
    gsu_by_tpm = peak_tpm / constants["tpm_per_gsu"]
    gsu_by_rpm = peak_rpm / constants["rpm_per_gsu"]
    
    # Required GSUs is the maximum of the two constraints
    required_gsus = max(gsu_by_tpm, gsu_by_rpm)
    
    return math.ceil(required_gsus)

def analyze_utilization(df_rpm, df_tpm, model_id):
    """
    Analyzes historical data to provide recommendations.
    """
    if df_rpm.empty or df_tpm.empty:
        return {
            "status": "No data",
            "recommendation": "Maintain PayGo (Insufficient metrics to analyze)",
            "gsus": 0
        }
    
    peak_rpm = df_rpm["value"].max()
    peak_tpm = df_tpm["value"].max()
    avg_rpm = df_rpm["value"].mean()
    
    constants = MODEL_CONSTANTS.get(model_id, MODEL_CONSTANTS["gemini-1.5-pro"])
    tpm_weight = constants["tpm_per_gsu"]
    rpm_weight = constants["rpm_per_gsu"]

    gsu_by_tpm = peak_tpm / tpm_weight
    gsu_by_rpm = peak_rpm / rpm_weight
    
    required_gsus = calculate_required_gsus(peak_tpm, peak_rpm, model_id)
    
    # Strategy logic
    spikiness_ratio = peak_rpm / avg_rpm if avg_rpm > 0 else 0
    
    recommendation = ""
    strategy = ""
    
    if required_gsus >= 1:
        if spikiness_ratio < 1.5:
            strategy = "Base Load"
            recommendation = f"Purchase {required_gsus} GSUs of Provisioned Throughput for consistent performance."
        else:
            strategy = "Spillover"
            # Recommend PT for the average load, PayGo for spikes
            base_gsus = calculate_required_gsus(avg_rpm * (peak_tpm/peak_rpm), avg_rpm, model_id)
            recommendation = f"Purchase {base_gsus} GSUs for base load and use Priority PayGo for spikes (Spikiness Ratio: {spikiness_ratio:.2f})."
    else:
        strategy = "Non-Critical"
        recommendation = "Maintain Standard PayGo. Utilization is well within shared capacity limits."

    return {
        "peak_rpm": peak_rpm,
        "peak_tpm": peak_tpm,
        "required_gsus": required_gsus,
        "gsu_by_tpm": gsu_by_tpm,
        "gsu_by_rpm": gsu_by_rpm,
        "tpm_weight": tpm_weight,
        "rpm_weight": rpm_weight,
        "strategy": strategy,
        "recommendation": recommendation,
        "spikiness_ratio": spikiness_ratio,
        "avg_rpm": avg_rpm
    }
