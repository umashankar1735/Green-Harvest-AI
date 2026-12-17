import os
import re
import streamlit as st
from groq import Groq

# Current Groq free-tier / production models to try in order
MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]


def _get_groq_api_key():
    """Safely read GROQ_API_KEY from environment or Streamlit secrets."""
    env_key = (os.environ.get("GROQ_API_KEY") or "").strip()
    if env_key:
        return env_key
    try:
        secret_val = st.secrets.get("GROQ_API_KEY")
        return str(secret_val).strip() if secret_val else ""
    except Exception:
        return ""


def _set_llm_status(message):
    try:
        st.session_state["llm_status"] = message
    except Exception:
        pass


def _sanitize_error(err):
    text = f"{type(err).__name__}: {err}"
    text = re.sub(r"gsk_[A-Za-z0-9_-]+", "[REDACTED]", text)
    return text[:180]


def _clean_text(val, default):
    if val is None or (isinstance(val, float) and val != val):
        return default
    text = str(val).strip()
    return text if text else default


def _build_structured_fallback(context=None):
    """Build deterministic crop/weather/market advice when no live LLM key responds."""
    ctx = context or {}
    farmer = ctx.get("farmer") or {}
    weather = ctx.get("weather") or {}
    agro = ctx.get("agro") or {}
    market = ctx.get("market") or {}

    name = _clean_text(farmer.get("Name"), "Farmer")
    crop = _clean_text(farmer.get("Crop"), "Crop")
    location = _clean_text(farmer.get("Location"), "Region")
    soil = _clean_text(farmer.get("SoilType"), "Soil")
    season = _clean_text(farmer.get("Season"), "Current Season")
    irrigation = _clean_text(farmer.get("Irrigation"), "Standard")

    fertilizer = _clean_text(agro.get("Fertilizer"), "Follow balanced NPK soil test dosage.")
    water_mgmt = _clean_text(agro.get("Water Management"), "Irrigate based on soil moisture retention.")
    pest_ctrl = _clean_text(agro.get("Pest Control"), "Scout leaves weekly for early pest activity.")
    general_advice = _clean_text(agro.get("General Advice"), "Maintain field drainage and crop spacing.")

    temp = _clean_text(weather.get("Temperature"), "Seasonal range")
    rainfall = _clean_text(weather.get("Rainfall"), "Moderate")
    advisory = _clean_text(weather.get("Advisory"), "Monitor local weather updates before spraying.")

    price = _clean_text(market.get("Current Price"), "Check mandi rate")
    demand = _clean_text(market.get("Demand Trend"), "Steady")
    trend = _clean_text(market.get("Price Trend"), "Stable")
    market_advice = _clean_text(market.get("Market Advice"), "Compare local mandi and FPO rates before sale.")

    return (
        f"### 1. Personalized Farming Recommendations ({name} — {crop})\n"
        f"- **Nutrient Plan ({soil} Soil):** {fertilizer}\n"
        f"- **Irrigation ({irrigation}):** {water_mgmt}\n"
        f"- **Crop Care:** {general_advice}\n\n"
        f"### 2. Potential Risks to Watch ({location})\n"
        f"- **Weather Outlook:** {temp}, Rainfall: {rainfall}. {advisory}\n"
        f"- **Pest & Disease Control:** {pest_ctrl}\n\n"
        f"### 3. Suggested Actions for {season}\n"
        f"- Inspect {soil.lower()} moisture retention before scheduling your next {irrigation.lower()} irrigation cycle.\n"
        f"- Time fertilizer application during dry weather windows.\n\n"
        f"### 4. Market Strategy Advice\n"
        f"- **Current Rate:** {price} | **Demand:** {demand} ({trend} trend)\n"
        f"- **Strategy:** {market_advice}"
    )


def generate_llm_advice(prompt, context=None):
    api_key = _get_groq_api_key()
    if not api_key:
        _set_llm_status("Offline agronomic engine active (GROQ_API_KEY missing in Streamlit Secrets).")
        return _build_structured_fallback(context)

    try:
        client = Groq(api_key=api_key)
    except Exception as err:
        _set_llm_status(f"Offline agronomic engine active (Groq client init error: {_sanitize_error(err)})")
        return _build_structured_fallback(context)

    last_error = "Unknown error"

    for model in MODELS:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are AgriGPT, a practical sustainable farming advisor for Indian agriculture. "
                            "Give concise, actionable recommendations tailored to the farmer's crop, soil, season, "
                            "irrigation method, weather forecast, and market trends."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
            )
            content = response.choices[0].message.content
            if content and content.strip():
                _set_llm_status(f"Live AI active via Groq (`{model}`)")
                return content
        except Exception as err:
            last_error = f"{model} -> {_sanitize_error(err)}"
            continue

    _set_llm_status(f"Offline agronomic engine active (Groq unavailable: {last_error})")
    return _build_structured_fallback(context)
