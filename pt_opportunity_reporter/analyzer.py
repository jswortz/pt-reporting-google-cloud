import math

# Refined model profiles based on official documentation
# TPS: Tokens Per Second, burndown rates: multiplier for input/output tokens
# Refs:
# https://docs.cloud.google.com/vertex-ai/generative-ai/docs/provisioned-throughput/measure-provisioned-throughput
# https://docs.cloud.google.com/vertex-ai/generative-ai/docs/supported-models

MODEL_PROFILES = {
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
    # Note: Using base burndown rates (input < 200k)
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

# Alias mapping for easier lookup and backward compatibility
MODEL_ALIASES = {
    # Gemini Aliases
    "gemini-1.5-pro": "gemini-2.5-pro",
    "gemini-1.5-flash": "gemini-2.0-flash-001",
    "gemini-2.0-flash": "gemini-2.0-flash-001",
    "gemini-2.0-flash-lite": "gemini-2.0-flash-lite-001",
    "gemini-1.5-pro-001": "gemini-2.5-pro",
    "gemini-1.5-pro-002": "gemini-2.5-pro",
    "gemini-1.5-flash-001": "gemini-2.0-flash-001",
    "gemini-1.5-flash-002": "gemini-2.0-flash-001",
    "gemini-3.1-pro": "gemini-3.1-pro-preview",
    "gemini-3-pro": "gemini-3-pro-preview",
    "gemini-3-flash": "gemini-3-flash-preview",
    "gemini-3-pro-image": "gemini-3-pro-image-preview",
    "gemini-2.5-flash-lite-preview-09-2025": "gemini-2.5-flash-lite",
    
    # Claude Aliases
    "claude-3-5-sonnet-20241022": "claude-3.5-sonnet-v2",
    "anthropic-claude-3-5-sonnet": "claude-3.5-sonnet-v2",
    "anthropic-claude-3-5-haiku": "claude-3.5-haiku",
    "claude-3-5-sonnet": "claude-3.5-sonnet-v2",
    "claude-3-5-sonnet-v2": "claude-3.5-sonnet-v2",
    "claude-3-5-haiku": "claude-3.5-haiku",
    "claude-3-haiku": "claude-3-haiku",
    "claude-sonnet": "claude-3.5-sonnet-v2",
    "claude-opus": "claude-3-opus",
}

def get_profile(model_id):
    """Retrieves the profile for a model, handling aliases."""
    base_id = MODEL_ALIASES.get(model_id, model_id)
    return MODEL_PROFILES.get(base_id)

def calculate_required_gsus(peak_in_tpm, peak_out_tpm, peak_rpm, model_id):
    """
    Calculates the number of GSUs required based on peak consumption and burndown rates.
    """
    profile = get_profile(model_id)
    if not profile:
        return 0, 0, 0, 0, 0
        
    in_tps = (peak_in_tpm * profile["input_burndown"]) / 60
    out_tps = (peak_out_tpm * profile["output_burndown"]) / 60
    total_tps = in_tps + out_tps
    
    gsu_by_tpm = total_tps / profile["tps_per_gsu"]
    gsu_by_rpm = peak_rpm / profile["rpm_per_gsu"]
    
    required_gsus = math.ceil(max(gsu_by_tpm, gsu_by_rpm))
    
    return required_gsus, gsu_by_tpm, gsu_by_rpm, profile["tps_per_gsu"] * 60, profile["rpm_per_gsu"]

def analyze_utilization(df_rpm, df_in_tpm, df_out_tpm, model_id):
    """
    Analyzes historical data to provide recommendations.
    df_rpm: DataFrame containing RPM usage and error_count.
    """
    if df_rpm.empty or df_in_tpm.empty or df_out_tpm.empty:
        return {
            "status": "No data",
            "recommendation": "Maintain PayGo (Insufficient metrics to analyze)",
            "gsus": 0
        }
    
    peak_rpm = df_rpm["value"].max()
    peak_in_tpm = df_in_tpm["value"].max()
    peak_out_tpm = df_out_tpm["value"].max()
    avg_rpm = df_rpm["value"].mean()
    total_429s = df_rpm["error_count"].sum() if "error_count" in df_rpm.columns else 0
    
    # Strategy logic
    spikiness_ratio = peak_rpm / avg_rpm if avg_rpm > 0 else 0
    
    profile = get_profile(model_id)
    if not profile:
        return {
            "model_id": model_id,
            "peak_rpm": peak_rpm,
            "peak_in_tpm": peak_in_tpm,
            "peak_out_tpm": peak_out_tpm,
            "peak_tpm": peak_in_tpm + peak_out_tpm,
            "total_429s": total_429s,
            "required_gsus": 0,
            "gsu_by_tpm": 0,
            "gsu_by_rpm": 0,
            "tpm_weight": 0,
            "rpm_weight": 0,
            "input_burndown": 1.0,
            "output_burndown": 1.0,
            "tps_per_gsu": 0,
            "strategy": "Incompatible",
            "recommendation": f"Model {model_id} constants not vetted. Cannot provide recommendation.",
            "spikiness_ratio": spikiness_ratio,
            "avg_rpm": avg_rpm
        }
        
    required_gsus, gsu_by_tpm, gsu_by_rpm, tpm_weight, rpm_weight = calculate_required_gsus(
        peak_in_tpm, peak_out_tpm, peak_rpm, model_id
    )
    
    recommendation = ""
    strategy = ""
    
    if required_gsus >= 1 or total_429s > 0:
        if total_429s > 0:
            strategy = "Critical Blockage"
            recommendation = f"URGENT: Encountered {int(total_429s)} status 429 errors. Purchase at least {required_gsus} GSUs immediately to resolve quota exhaustion."
        elif spikiness_ratio < 1.5:
            strategy = "Base Load"
            recommendation = f"Purchase {required_gsus} GSUs of Provisioned Throughput for consistent performance."
        else:
            strategy = "Spillover"
            avg_in_tpm = df_in_tpm["value"].mean()
            avg_out_tpm = df_out_tpm["value"].mean()
            base_gsus, _, _, _, _ = calculate_required_gsus(avg_in_tpm, avg_out_tpm, avg_rpm, model_id)
            recommendation = f"Purchase {base_gsus} GSUs for base load and use Priority PayGo for spikes (Spikiness Ratio: {spikiness_ratio:.2f})."
    else:
        strategy = "Non-Critical"
        recommendation = "Maintain Standard PayGo. Utilization is well within shared capacity limits."

    return {
        "model_id": model_id,
        "peak_rpm": peak_rpm,
        "peak_in_tpm": peak_in_tpm,
        "peak_out_tpm": peak_out_tpm,
        "peak_tpm": peak_in_tpm + peak_out_tpm,
        "total_429s": total_429s,
        "required_gsus": required_gsus,
        "gsu_by_tpm": gsu_by_tpm,
        "gsu_by_rpm": gsu_by_rpm,
        "tpm_weight": tpm_weight,
        "rpm_weight": rpm_weight,
        "input_burndown": profile.get("input_burndown", 1.0),
        "output_burndown": profile.get("output_burndown", 1.0),
        "tps_per_gsu": profile.get("tps_per_gsu"),
        "strategy": strategy,
        "recommendation": recommendation,
        "spikiness_ratio": spikiness_ratio,
        "avg_rpm": avg_rpm
    }
