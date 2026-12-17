import html
import json
import re
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from agents.expert_agent import (
    get_agro_advice,
    get_crop_diseases,
    get_crop_list,
    get_irrigation_list,
    get_soil_list,
)
from agents.market_agent import get_market_insights
from agents.orchestrator import orchestrate_response
from agents.weather_agent import STATE_CITIES, get_weather_forecast
from utils.db_utils import get_recent_interactions, init_db, log_interaction
from utils.llm_utils import analyze_leaf_image, transcribe_voice_audio

st.set_page_config(
    page_title="GreenHarvest AI — AgriGPT",
    page_icon="🌾",
    layout="wide",
)

init_db()

LANGUAGES = [
    "English",
    "Hindi (हिन्दी)",
    "Telugu (తెలుగు)",
    "Tamil (தமிழ்)",
    "Kannada (ಕನ್ನಡ)",
    "Malayalam (മലയാളം)",
    "Marathi (मराठी)",
]

TTS_LANG_CODES = {
    "English": "en-IN",
    "Hindi (हिन्दी)": "hi-IN",
    "Telugu (తెలుగు)": "te-IN",
    "Tamil (தமிழ்)": "ta-IN",
    "Kannada (ಕನ್ನಡ)": "kn-IN",
    "Malayalam (മലയാളം)": "ml-IN",
    "Marathi (मराठी)": "mr-IN",
}

REGIONS = list(STATE_CITIES.keys()) + ["Other (Custom City / State)"]

SEASONS = ["Kharif", "Rabi", "Zaid"]

_e = html.escape


def _card_container():
    try:
        return st.container(border=True)
    except TypeError:
        return st.container()


def _safe_dataframe(df):
    try:
        st.dataframe(df, use_container_width=True, hide_index=True)
    except TypeError:
        st.dataframe(df, use_container_width=True)


def _safe_image(img, caption):
    try:
        st.image(img, caption=caption, use_container_width=True)
    except TypeError:
        st.image(img, caption=caption, use_column_width=True)


def _render_tts_button(text, lang_label):
    clean = re.sub(r"[#*`_>|]+", " ", str(text or ""))
    clean = re.sub(r"\s+", " ", clean).strip()[:1200]
    if not clean:
        return
    lang_code = TTS_LANG_CODES.get(lang_label, "en-IN")
    components.html(
        f"""
        <html><body style="margin:0;padding:2px 0;background:transparent;">
        <div style="display:flex;gap:8px;align-items:center;font-family:'Plus Jakarta Sans',sans-serif;">
          <button id="speakBtn" style="padding:7px 14px;border-radius:10px;border:none;background:#059669;color:#ffffff;font-weight:700;font-size:12px;cursor:pointer;">
            🔊 Read Answer Aloud
          </button>
          <button id="stopBtn" style="padding:7px 12px;border-radius:10px;border:1px solid #94a3b8;background:#334155;color:#ffffff;font-weight:600;font-size:12px;cursor:pointer;">
            ⏹ Stop
          </button>
        </div>
        <script>
          const text = {json.dumps(clean)};
          const lang = {json.dumps(lang_code)};
          const speakBtn = document.getElementById("speakBtn");
          const stopBtn = document.getElementById("stopBtn");
          if (!("speechSynthesis" in window)) {{
            speakBtn.disabled = true;
            speakBtn.textContent = "Speech unsupported in this browser";
          }} else {{
            speakBtn.onclick = () => {{
              window.speechSynthesis.cancel();
              const u = new SpeechSynthesisUtterance(text);
              u.lang = lang;
              window.speechSynthesis.speak(u);
            }};
            stopBtn.onclick = () => window.speechSynthesis.cancel();
          }}
        </script>
        </body></html>
        """,
        height=44,
    )


def _inject_elyro_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        .block-container {
            padding-top: 3.75rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1280px !important;
        }
        /* Primary CTA aligned with Agri Emerald palette */
        button[kind="primary"], [data-testid="baseButton-primary"] {
            background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
            border: 1px solid #059669 !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
            box-shadow: 0 2px 6px rgba(5, 150, 105, 0.22) !important;
        }
        button[kind="primary"]:hover, [data-testid="baseButton-primary"]:hover {
            background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
            border-color: #10b981 !important;
        }
        [data-testid="stExpander"] {
            border-radius: 16px !important;
            border: 1px solid rgba(148, 163, 184, 0.22) !important;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05) !important;
            overflow: hidden;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px !important;
            border-color: rgba(148, 163, 184, 0.24) !important;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04) !important;
        }
        /* Elyro Top Header Bar */
        .gh-header {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            padding: 15px 20px;
            margin-top: 4px;
            border-radius: 16px;
            border: 1px solid rgba(148, 163, 184, 0.24);
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.08) 0%, rgba(15, 23, 42, 0.03) 100%);
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
            margin-bottom: 14px;
        }
        .gh-brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .gh-logo {
            width: 44px;
            height: 44px;
            border-radius: 12px;
            background: linear-gradient(135deg, #059669 0%, #0d9488 100%);
            color: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            flex-shrink: 0;
            box-shadow: 0 4px 10px rgba(5, 150, 105, 0.25);
        }
        .gh-title-row {
            display: flex;
            align-items: center;
            gap: 9px;
            flex-wrap: wrap;
        }
        .gh-title {
            font-size: 1.35rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin: 0 !important;
            padding: 0 !important;
            line-height: 1.15 !important;
        }
        .gh-badge {
            display: inline-flex;
            align-items: center;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            background: rgba(16, 185, 129, 0.16);
            color: #10b981;
            border: 1px solid rgba(16, 185, 129, 0.35);
        }
        .gh-subtitle {
            font-size: 0.82rem;
            opacity: 0.78;
            margin: 3px 0 0 0;
        }
        .gh-header-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            align-items: center;
        }
        .gh-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 5px 11px;
            border-radius: 10px;
            font-size: 12px;
            font-weight: 600;
            border: 1px solid rgba(148, 163, 184, 0.26);
            background: rgba(148, 163, 184, 0.08);
            white-space: nowrap;
        }
        /* Elyro 4-Card Top Summary KPI Strip */
        .gh-kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 14px;
            margin-bottom: 16px;
            align-items: stretch;
        }
        .gh-kpi-card {
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 16px;
            padding: 14px 16px;
            background: rgba(148, 163, 184, 0.04);
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-height: 118px;
        }
        .gh-acc-blue { border-top: 4px solid #0b5cab; }
        .gh-acc-green { border-top: 4px solid #059669; }
        .gh-acc-amber { border-top: 4px solid #d97706; }
        .gh-acc-violet { border-top: 4px solid #7c3aed; }
        .gh-acc-teal { border-top: 4px solid #0d9488; }
        .gh-acc-rose { border-top: 4px solid #e11d48; }
        .gh-kpi-label {
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            opacity: 0.72;
            margin-bottom: 6px;
        }
        .gh-kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-variant-numeric: tabular-nums;
            font-size: 1.24rem;
            font-weight: 700;
            line-height: 1.25;
            margin-bottom: 10px;
        }
        .gh-kpi-sub {
            border: 1px solid rgba(148, 163, 184, 0.2);
            background: rgba(148, 163, 184, 0.07);
            border-radius: 9px;
            padding: 6px 9px;
            font-size: 11.5px;
            font-weight: 600;
            opacity: 0.88;
            margin-top: auto;
        }
        /* Equal-Height 3x2 Service Grid */
        .gh-service-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
            align-items: stretch;
            margin-top: 4px;
            margin-bottom: 6px;
        }
        .gh-service-card {
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 15px;
            padding: 15px 16px;
            background: rgba(148, 163, 184, 0.04);
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            height: 100%;
        }
        .gh-service-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            margin-bottom: 8px;
        }
        .gh-service-title {
            font-size: 0.94rem;
            font-weight: 700;
            margin: 0;
        }
        .gh-tag {
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            padding: 2px 7px;
            border-radius: 6px;
            border: 1px solid rgba(148, 163, 184, 0.28);
            opacity: 0.85;
            white-space: nowrap;
        }
        .gh-service-body {
            font-size: 0.85rem;
            line-height: 1.5;
            opacity: 0.9;
            margin: 0;
            flex: 1;
        }
        /* Section Mini Header inside Bordered Containers */
        .gh-sec-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 10px;
            margin-bottom: 10px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.2);
        }
        .gh-sec-title {
            font-size: 12px;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            opacity: 0.86;
            margin: 0;
        }
        /* Profile Pill Strip & KV Cards */
        .gh-profile-strip {
            display: grid;
            grid-template-columns: repeat(6, minmax(0, 1fr));
            gap: 10px;
            margin-top: 8px;
        }
        .gh-kv-cell {
            border: 1px solid rgba(148, 163, 184, 0.2);
            background: rgba(148, 163, 184, 0.05);
            border-radius: 11px;
            padding: 8px 11px;
        }
        .gh-kv-k {
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            opacity: 0.68;
            margin-bottom: 2px;
        }
        .gh-kv-v {
            font-size: 0.86rem;
            font-weight: 700;
            word-break: break-word;
        }
        .gh-kv-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
            margin-bottom: 10px;
        }
        @media (max-width: 1024px) {
            .gh-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .gh-service-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .gh-profile-strip { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        }
        @media (max-width: 640px) {
            .gh-kpi-grid { grid-template-columns: 1fr; }
            .gh-service-grid { grid-template-columns: 1fr; }
            .gh-profile-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .gh-kv-grid { grid-template-columns: 1fr; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_top_header(farmer, farm_acres, lang_label):
    loc = _e(str(farmer.get("Location", "India")))
    crop = _e(str(farmer.get("Crop", "Crop")))
    season = _e(str(farmer.get("Season", "Kharif")))
    lang_short = _e(str(lang_label).split(" ")[0])
    st.markdown(
        (
            '<div class="gh-header">'
            '<div class="gh-brand">'
            '<div class="gh-logo">🌾</div>'
            '<div>'
            '<div class="gh-title-row">'
            '<div class="gh-title">GreenHarvest AI</div>'
            '<span class="gh-badge">AgriGPT Multi-Agent</span>'
            '</div>'
            '<p class="gh-subtitle">Real-time weather, acreage-scaled agronomy, AI leaf diagnostics &amp; mandi intelligence</p>'
            '</div>'
            '</div>'
            '<div class="gh-header-pills">'
            f'<span class="gh-pill">📍 {loc}</span>'
            f'<span class="gh-pill">🌱 {crop} · {season}</span>'
            f'<span class="gh-pill">📐 {farm_acres:g} ac</span>'
            f'<span class="gh-pill">🌐 {lang_short}</span>'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


def _extract_npk_summary(fert_text, farm_acres):
    match = re.search(r"total:\s*(~[^\(]+)", str(fert_text or ""), re.IGNORECASE)
    if match:
        return match.group(1).strip().rstrip(".")
    return f"Scaled for {farm_acres:g} ac"


def _extract_bag_summary(fert_text):
    match = re.search(r"\((approx[^\)]+)\)", str(fert_text or ""), re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return "Balanced N-P-K dose calculated"


def _clip_text(text, max_len=72):
    txt = str(text or "").strip()
    if len(txt) <= max_len:
        return txt
    clipped = txt[: max_len - 1].rsplit(" ", 1)[0].rstrip(".,;:-— ")
    return f"{clipped}…"


def _render_kpi_strip(weather_res, agro_res, market_res, farm_acres, location_label=""):
    temp_raw = str(weather_res.get("Temperature", "N/A"))
    temp_val = temp_raw.split("(")[0].strip() or "N/A"
    hum_val = str(weather_res.get("Humidity", "N/A"))
    cond_val = _clip_text(
        weather_res.get("Condition") or weather_res.get("Forecast") or weather_res.get("Advisory", "Forecast active"),
        max_len=64,
    )
    city_tag = str(location_label).split(",")[0].strip()
    weather_title = f"🌦️ Live Weather · {city_tag}" if city_tag else "🌦️ Live Weather"

    price_raw = str(market_res.get("Current Price", "Check e-NAM"))
    price_val = price_raw.split("(")[0].strip()
    demand_val = str(market_res.get("Demand Trend", "Moderate"))
    trend_val = str(market_res.get("Price Trend", "Stable"))

    est_raw = str(market_res.get("Estimated Harvest Output", ""))
    if "(Est. Gross Revenue:" in est_raw:
        qty_val = est_raw.split("(Est. Gross Revenue:")[0].strip()
        rev_val = "Est. Gross: " + est_raw.split("(Est. Gross Revenue:")[1].rstrip(")").strip()
    else:
        qty_val = est_raw or f"{farm_acres:g} ac Plot"
        rev_val = "Select core crop for ₹ yield band"

    fert_text = str(agro_res.get("Fertilizer", ""))
    npk_val = _extract_npk_summary(fert_text, farm_acres)
    bag_val = _extract_bag_summary(fert_text)

    st.markdown(
        (
            '<div class="gh-kpi-grid">'
            '<div class="gh-kpi-card gh-acc-blue">'
            f'<div class="gh-kpi-label">{_e(weather_title)}</div>'
            f'<div class="gh-kpi-value">{_e(temp_val)}</div>'
            f'<div class="gh-kpi-sub">Humidity: {_e(hum_val)} · {_e(cond_val)}</div>'
            '</div>'
            '<div class="gh-kpi-card gh-acc-green">'
            '<div class="gh-kpi-label">📈 Mandi Benchmark</div>'
            f'<div class="gh-kpi-value">{_e(price_val)}</div>'
            f'<div class="gh-kpi-sub">Demand: {_e(demand_val)} · Trend: {_e(trend_val)}</div>'
            '</div>'
            '<div class="gh-kpi-card gh-acc-amber">'
            '<div class="gh-kpi-label">🌾 Est. Harvest Output</div>'
            f'<div class="gh-kpi-value">{_e(qty_val)}</div>'
            f'<div class="gh-kpi-sub">{_e(rev_val)}</div>'
            '</div>'
            '<div class="gh-kpi-card gh-acc-violet">'
            f'<div class="gh-kpi-label">🧪 Fertilizer Target ({farm_acres:g} ac)</div>'
            f'<div class="gh-kpi-value">{_e(npk_val)}</div>'
            f'<div class="gh-kpi-sub">{_e(bag_val)}</div>'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


def _render_profile_strip(farmer, farm_acres):
    cells = [
        ("Farmer", farmer.get("Name", "Farmer")),
        ("Location", farmer.get("Location", "-")),
        ("Crop", farmer.get("Crop", "-")),
        ("Soil Type", farmer.get("SoilType", "-")),
        ("Season", farmer.get("Season", "-")),
        ("Irrigation · Area", f"{farmer.get('Irrigation', '-')} · {farm_acres:g} ac"),
    ]
    inner = "".join(
        f'<div class="gh-kv-cell"><div class="gh-kv-k">{_e(k)}</div><div class="gh-kv-v">{_e(str(v))}</div></div>'
        for k, v in cells
    )
    st.markdown(f'<div class="gh-profile-strip">{inner}</div>', unsafe_allow_html=True)


def _render_service_grid(farmer, agro_res, weather_res, farm_acres):
    cards = [
        (
            "gh-acc-green",
            f"🧪 Fertilizer Suggestions ({farm_acres:g} ac)",
            "NPK & Bags",
            agro_res.get("Fertilizer", ""),
        ),
        (
            "gh-acc-teal",
            f"🌱 Soil Health ({farmer.get('SoilType', 'Soil')})",
            "Soil Care",
            agro_res.get("Soil Health", ""),
        ),
        (
            "gh-acc-amber",
            "🐛 Pest Control",
            "IPM Guide",
            agro_res.get("Pest Control", ""),
        ),
        (
            "gh-acc-rose",
            "🩺 Crop Disease Remedies",
            "Pathology",
            agro_res.get("Diseases & Remedies", ""),
        ),
        (
            "gh-acc-blue",
            "🌦️ Live Weather Advisory",
            "Open-Meteo",
            f"Temp: {weather_res.get('Temperature', '')} | Humidity: {weather_res.get('Humidity', '')} — {weather_res.get('Advisory', '')}",
        ),
        (
            "gh-acc-violet",
            "🌾 Seed Selection Help",
            "Varieties",
            agro_res.get("Recommended Seeds", ""),
        ),
    ]
    html_cards = "".join(
        (
            f'<div class="gh-service-card {acc}">'
            f'<div>'
            f'<div class="gh-service-head">'
            f'<h4 class="gh-service-title">{_e(title)}</h4>'
            f'<span class="gh-tag">{_e(tag)}</span>'
            f'</div>'
            f'<p class="gh-service-body">{_e(str(body))}</p>'
            f'</div>'
            f'</div>'
        )
        for acc, title, tag, body in cards
    )
    st.markdown(f'<div class="gh-service-grid">{html_cards}</div>', unsafe_allow_html=True)


def _render_kv_grid(data_dict):
    cells = "".join(
        f'<div class="gh-kv-cell"><div class="gh-kv-k">{_e(str(k))}</div><div class="gh-kv-v">{_e(str(v))}</div></div>'
        for k, v in (data_dict or {}).items()
    )
    st.markdown(f'<div class="gh-kv-grid">{cells}</div>', unsafe_allow_html=True)


_inject_elyro_styles()

# Clean Farmer-Focused Sidebar (no developer API key inputs exposed to end users)
with st.sidebar:
    st.header("⚙️ Advisory Settings")
    selected_language = st.selectbox("Preferred Language", LANGUAGES, index=0)
    farm_acres = st.number_input("Land Area (Acres)", min_value=0.25, max_value=500.0, value=2.0, step=0.5)

    st.divider()
    with st.expander("🛡️ About GreenHarvest AI", expanded=True):
        st.markdown(
            "- **Real-Time Weather:** Open-Meteo 3-day temperature, humidity & rain forecast.\n"
            "- **Scaled Agronomy:** NPK bags, irrigation & yield economics scaled automatically to your land acreage.\n"
            "- **Secure Backend:** AI credentials stay strictly server-side with automatic fallback protection."
        )

def _state_slug(state_name):
    return re.sub(r"[^a-z0-9]+", "_", str(state_name or "india").lower()).strip("_") or "india"


def _city_options_for(state_name):
    cities = STATE_CITIES.get(state_name)
    if cities:
        return list(cities) + ["Other (Custom City)"]
    return ["Other (Custom City)"]


def _resolve_active_farmer(preset_df, farm_acres):
    crop_list = get_crop_list()
    soil_list = get_soil_list()
    irr_list = get_irrigation_list()
    mode = st.session_state.get("gh_mode", "Select Existing Farmer")

    if mode == "Select Existing Farmer" and not preset_df.empty and "Name" in preset_df.columns:
        names = list(preset_df["Name"].unique())
        picked = st.session_state.get("gh_existing_name", names[0])
        if picked not in names:
            picked = names[0]
        farmer = preset_df[preset_df["Name"] == picked].iloc[0].to_dict()
        state_val = str(farmer.get("Location", "Tamil Nadu")).strip() or "Tamil Nadu"
        slug = _state_slug(state_val)
        city_opts = _city_options_for(state_val)
        city_pick = st.session_state.get(f"gh_existing_city_{slug}", city_opts[0])
        if str(city_pick).startswith("Other"):
            city_val = str(st.session_state.get(f"gh_existing_city_custom_{slug}", city_opts[0])).strip() or city_opts[0]
        else:
            city_val = str(city_pick).strip()
        farmer["State"] = state_val
        farmer["City"] = city_val
        farmer["Location"] = f"{city_val}, {state_val}" if city_val and city_val.lower() != state_val.lower() else state_val
        farmer["AreaAcres"] = farm_acres
        return farmer

    region_pick = st.session_state.get("gh_region_pick", REGIONS[0])
    if str(region_pick).startswith("Other"):
        raw_custom = str(st.session_state.get("gh_region_custom", "Guntur, Andhra Pradesh")).strip() or "Guntur, Andhra Pradesh"
        parts = [p.strip() for p in raw_custom.split(",", 1)]
        city_val = parts[0]
        state_val = parts[1] if len(parts) > 1 else parts[0]
        loc_val = raw_custom
    else:
        state_val = str(region_pick).strip() or "Tamil Nadu"
        slug = _state_slug(state_val)
        city_opts = _city_options_for(state_val)
        city_pick = st.session_state.get(f"gh_new_city_{slug}", city_opts[0])
        if str(city_pick).startswith("Other"):
            city_val = str(st.session_state.get(f"gh_new_city_custom_{slug}", "")).strip() or city_opts[0]
        else:
            city_val = str(city_pick).strip()
        loc_val = f"{city_val}, {state_val}"

    crop_pick = st.session_state.get("gh_crop_pick", crop_list[0] if crop_list else "Rice")
    crop_val = st.session_state.get("gh_crop_custom", "Chilli") if str(crop_pick).startswith("Other") else crop_pick

    return {
        "Name": str(st.session_state.get("gh_name", "Kiran")).strip() or "Farmer",
        "State": state_val,
        "City": city_val,
        "Location": loc_val,
        "Crop": str(crop_val).strip() or "Rice",
        "SoilType": st.session_state.get("gh_soil", soil_list[0] if soil_list else "Clay"),
        "Season": st.session_state.get("gh_season", SEASONS[0]),
        "Irrigation": st.session_state.get("gh_irrigation", irr_list[1] if len(irr_list) > 1 else "Drip"),
        "AreaAcres": farm_acres,
    }


preset_df = pd.DataFrame()
try:
    preset_df = pd.read_csv("data/farmer_advisor_dataset.csv")
except FileNotFoundError:
    pass

selected_farmer = _resolve_active_farmer(preset_df, farm_acres)

# Live Data Fetch for Top Header, KPI Strip, and 6-Card Dashboard
live_weather_preview = get_weather_forecast(
    region=selected_farmer.get("Location", "Unknown"),
    season=selected_farmer.get("Season", "Kharif"),
)
live_agro_preview = get_agro_advice(
    crop=selected_farmer.get("Crop", "Rice"),
    soil_type=selected_farmer.get("SoilType", "Clay"),
    irrigation=selected_farmer.get("Irrigation", "Drip"),
    season=selected_farmer.get("Season", "Kharif"),
    area_acres=farm_acres,
)
live_market_preview = get_market_insights(
    crop=selected_farmer.get("Crop", "Rice"),
    region=selected_farmer.get("Location", "Unknown"),
    area_acres=farm_acres,
)

# Top Elyro Header & KPI Summary Strip (at very top of page)
_render_top_header(selected_farmer, farm_acres, selected_language)
_render_kpi_strip(
    live_weather_preview,
    live_agro_preview,
    live_market_preview,
    farm_acres,
    location_label=selected_farmer.get("Location", ""),
)

# Section 1: Farmer Profile & Parameters (Collapsible Card like Elyro)
with st.expander("👩‍🌾 Farmer Profile & Farm Parameters", expanded=True):
    input_mode = st.radio(
        "Choose Profile Mode",
        ["Select Existing Farmer", "Enter New Farmer Details"],
        horizontal=True,
        key="gh_mode",
    )

    if input_mode == "Select Existing Farmer" and not preset_df.empty and "Name" in preset_df.columns:
        ex_c1, ex_c2 = st.columns(2, gap="medium")
        with ex_c1:
            selected_name = st.selectbox("Select Farmer", preset_df["Name"].unique(), key="gh_existing_name")
        base_farmer = preset_df[preset_df["Name"] == selected_name].iloc[0].to_dict()
        ex_state = str(base_farmer.get("Location", "Tamil Nadu")).strip() or "Tamil Nadu"
        ex_slug = _state_slug(ex_state)
        ex_cities = _city_options_for(ex_state)
        with ex_c2:
            ex_city_pick = st.selectbox(f"City / District ({ex_state})", ex_cities, index=0, key=f"gh_existing_city_{ex_slug}")
        if str(ex_city_pick).startswith("Other"):
            ex_city = st.text_input(
                f"Enter City / Town in {ex_state}",
                value=ex_cities[0],
                key=f"gh_existing_city_custom_{ex_slug}",
            ).strip() or ex_cities[0]
        else:
            ex_city = ex_city_pick

        selected_farmer = dict(base_farmer)
        selected_farmer["State"] = ex_state
        selected_farmer["City"] = ex_city
        selected_farmer["Location"] = f"{ex_city}, {ex_state}"
        selected_farmer["AreaAcres"] = farm_acres
        _render_profile_strip(selected_farmer, farm_acres)
    else:
        r1c1, r1c2, r1c3 = st.columns(3, gap="medium")
        with r1c1:
            custom_name = st.text_input("Farmer Name", value="Kiran", key="gh_name")
        with r1c2:
            region_pick = st.selectbox("State", REGIONS, index=0, key="gh_region_pick")
        with r1c3:
            if str(region_pick).startswith("Other"):
                custom_region = st.text_input("Enter City, State", value="Guntur, Andhra Pradesh", key="gh_region_custom")
                new_city = custom_region.split(",")[0].strip() or "Guntur"
                new_state = custom_region.split(",")[1].strip() if "," in custom_region else new_city
            else:
                new_state = region_pick
                new_slug = _state_slug(new_state)
                new_cities = _city_options_for(new_state)
                city_pick = st.selectbox("City / District", new_cities, index=0, key=f"gh_new_city_{new_slug}")
                if str(city_pick).startswith("Other"):
                    new_city = new_cities[0]
                else:
                    new_city = city_pick

        r2c1, r2c2, r2c3, r2c4 = st.columns(4, gap="medium")
        with r2c1:
            crop_options = get_crop_list() + ["Other (Custom Crop)"]
            crop_pick = st.selectbox("Crop", crop_options, index=0, key="gh_crop_pick")
        with r2c2:
            custom_soil = st.selectbox("Soil Type", get_soil_list(), index=0, key="gh_soil")
        with r2c3:
            custom_season = st.selectbox("Season", SEASONS, index=0, key="gh_season")
        with r2c4:
            custom_irrigation = st.selectbox("Irrigation Method", get_irrigation_list(), index=1, key="gh_irrigation")

        need_custom_city = not str(region_pick).startswith("Other") and str(city_pick).startswith("Other")
        need_custom_crop = str(crop_pick).startswith("Other")
        custom_crop = crop_pick
        if need_custom_city or need_custom_crop:
            xc1, xc2 = st.columns(2, gap="medium")
            with xc1:
                if need_custom_city:
                    new_city = st.text_input(
                        f"Enter Custom City / Town in {new_state}",
                        value="",
                        placeholder="e.g. Pollachi",
                        key=f"gh_new_city_custom_{new_slug}",
                    ).strip() or new_cities[0]
            with xc2:
                if need_custom_crop:
                    custom_crop = st.text_input("Enter Crop Name", value="Chilli", key="gh_crop_custom")

        loc_combined = custom_region.strip() if str(region_pick).startswith("Other") else f"{new_city}, {new_state}"
        selected_farmer = {
            "Name": custom_name.strip() or "Farmer",
            "State": new_state,
            "City": new_city,
            "Location": loc_combined or "Thanjavur, Tamil Nadu",
            "Crop": custom_crop.strip() or "Rice",
            "SoilType": custom_soil,
            "Season": custom_season,
            "Irrigation": custom_irrigation,
            "AreaAcres": farm_acres,
        }
        _render_profile_strip(selected_farmer, farm_acres)

# Section 2: Equal-Height 3x2 Service Dashboard
with st.expander("📋 Field Service & Agronomy Dashboard", expanded=True):
    _render_service_grid(selected_farmer, live_agro_preview, live_weather_preview, farm_acres)

# Section 3: Balanced Two-Column Interactive Workspace
tool_col1, tool_col2 = st.columns(2, gap="medium")

with tool_col1:
    with _card_container():
        st.markdown(
            '<div class="gh-sec-head"><span class="gh-sec-title">🎙️ Voice &amp; Question Assistant</span><span class="gh-tag">Whisper + AgriGPT</span></div>',
            unsafe_allow_html=True,
        )
        if "farmer_question" not in st.session_state:
            st.session_state["farmer_question"] = ""
        if "voice_answer" not in st.session_state:
            st.session_state["voice_answer"] = ""
        if "voice_answer_status" not in st.session_state:
            st.session_state["voice_answer_status"] = ""

        audio_bytes = None
        audio_name = "voice_query.wav"
        if hasattr(st, "audio_input"):
            mic_audio = st.audio_input("Record voice question (optional)")
            if mic_audio is not None:
                audio_bytes = mic_audio.getvalue()
                audio_name = getattr(mic_audio, "name", "voice_query.wav")
        else:
            uploaded_audio = st.file_uploader("Upload voice clip (WAV/MP3/M4A)", type=["wav", "mp3", "m4a"])
            if uploaded_audio is not None:
                audio_bytes = uploaded_audio.getvalue()
                audio_name = uploaded_audio.name

        if audio_bytes is not None:
            if st.button("🎙️ Transcribe & Answer Voice Query", type="primary", use_container_width=True):
                with st.spinner("Transcribing voice & generating response..."):
                    transcript, v_err = transcribe_voice_audio(
                        audio_bytes,
                        filename=audio_name,
                        language=selected_language,
                    )
                    if transcript:
                        st.session_state["farmer_question"] = transcript
                        qa_res = orchestrate_response(
                            farmer_context=selected_farmer,
                            question=transcript,
                            language=selected_language,
                            quick_qa=True,
                        )
                        st.session_state["voice_answer"] = qa_res.get("LLM Response", "")
                        st.session_state["voice_answer_status"] = st.session_state.get("llm_status", "")
                    else:
                        st.warning(f"Could not transcribe audio automatically ({v_err}). You can type your question below.")

        farmer_question = st.text_area(
            "Ask a specific crop, fertilizer, pest, or mandi question (optional)",
            key="farmer_question",
            height=92,
            placeholder=f"e.g. Yellow spots noticed on my {selected_farmer.get('Crop')} leaves after rain — what should I do?",
        )

        if st.button("💬 Ask AgriGPT", use_container_width=True, disabled=not bool(farmer_question.strip())):
            with st.spinner("Generating direct answer..."):
                qa_res = orchestrate_response(
                    farmer_context=selected_farmer,
                    question=farmer_question,
                    language=selected_language,
                    quick_qa=True,
                )
                st.session_state["voice_answer"] = qa_res.get("LLM Response", "")
                st.session_state["voice_answer_status"] = st.session_state.get("llm_status", "")

        if st.session_state.get("voice_answer"):
            st.success(f"**Question:** {st.session_state.get('farmer_question', '').strip()}")
            st.markdown(st.session_state["voice_answer"])
            _render_tts_button(st.session_state["voice_answer"], selected_language)
            if st.session_state.get("voice_answer_status"):
                st.caption(st.session_state["voice_answer_status"])

with tool_col2:
    with _card_container():
        st.markdown(
            '<div class="gh-sec-head"><span class="gh-sec-title">🔬 Crop Disease Scanner &amp; AI Vision</span><span class="gh-tag">Leaf Diagnostics</span></div>',
            unsafe_allow_html=True,
        )
        if "vision_diagnosis" not in st.session_state:
            st.session_state["vision_diagnosis"] = ""
        if "vision_status" not in st.session_state:
            st.session_state["vision_status"] = ""

        crop_diseases = get_crop_diseases(selected_farmer.get("Crop"))
        disease_names = list(crop_diseases.keys())
        selected_symptom = st.selectbox(
            f"Select observed symptom / disease for {selected_farmer.get('Crop')}",
            disease_names,
        )
        if selected_symptom:
            st.info(f"**Remedy Guide ({selected_symptom}):** {crop_diseases[selected_symptom]}")

        leaf_photo = st.file_uploader(
            "Upload affected crop / leaf image for AI Diagnosis",
            type=["png", "jpg", "jpeg"],
        )
        if leaf_photo is not None:
            img_c1, img_c2 = st.columns([1, 2], gap="small")
            with img_c1:
                _safe_image(leaf_photo, f"{selected_farmer.get('Crop')} sample")
            with img_c2:
                st.caption("Image ready for Groq / Gemini Vision AI inspection. Diagnosis includes disease cause, organic & chemical treatment, and irrigation precaution.")
                if st.button("🔬 Analyze Leaf Image with AI", type="primary", use_container_width=True):
                    with st.spinner("Inspecting leaf photo with Vision AI..."):
                        diag_text, diag_status = analyze_leaf_image(
                            leaf_photo.getvalue(),
                            crop=selected_farmer.get("Crop", "Crop"),
                            soil=selected_farmer.get("SoilType", "Loamy"),
                            location=selected_farmer.get("Location", "India"),
                            language=selected_language,
                            symptom_hint=selected_symptom or "",
                        )
                        if diag_text:
                            st.session_state["vision_diagnosis"] = diag_text
                            st.session_state["vision_status"] = diag_status
                        else:
                            st.warning(diag_status)

        if st.session_state.get("vision_diagnosis"):
            st.markdown("#### 🩺 AI Leaf Photo Diagnosis")
            st.markdown(st.session_state["vision_diagnosis"])
            _render_tts_button(st.session_state["vision_diagnosis"], selected_language)
            if st.session_state.get("vision_status"):
                st.caption(st.session_state["vision_status"])

# Section 4: Primary Multi-Agent Orchestration Action Bar
with _card_container():
    cta_left, cta_right = st.columns([3, 1.2], gap="medium")
    with cta_left:
        st.markdown("**🚀 Full Multi-Agent Advisory Report**")
        st.caption(
            f"Combines weather for {selected_farmer.get('Location')}, scaled {farm_acres:g} ac NPK & yield economics for {selected_farmer.get('Crop')}, and AI action steps."
        )
    with cta_right:
        generate_clicked = st.button("🚀 Generate Farming Advice", type="primary", use_container_width=True)

if "full_advisory_result" not in st.session_state:
    st.session_state["full_advisory_result"] = None
if "full_advisory_status" not in st.session_state:
    st.session_state["full_advisory_status"] = ""

if generate_clicked:
    with st.spinner("Running multi-agent weather, soil, market & AI orchestration..."):
        res = orchestrate_response(
            farmer_context=selected_farmer,
            question=farmer_question,
            language=selected_language,
        )
        st.session_state["full_advisory_result"] = res
        st.session_state["full_advisory_status"] = st.session_state.get("llm_status", "")
        try:
            log_interaction(
                res["Farmer Info"],
                res["Weather Forecast"],
                res["Expert Advice"],
                res["Market Trends"],
            )
        except Exception:
            pass

result = st.session_state.get("full_advisory_result")
if result:
    w_res = result.get("Weather Forecast", {})
    m_res = result.get("Market Trends", {})

    with _card_container():
        st.markdown(
            '<div class="gh-sec-head"><span class="gh-sec-title">🤖 AI Action Plan &amp; Recommendations</span><span class="gh-tag">Multi-Agent Output</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(result.get("LLM Response", ""))
        _render_tts_button(result.get("LLM Response", ""), selected_language)
        adv_status = st.session_state.get("full_advisory_status") or st.session_state.get("llm_status")
        if adv_status:
            st.caption(adv_status)

    tab1, tab2, tab3, tab4 = st.tabs([
        "👨‍🌾 Farmer Context",
        "🌦️ Weather Forecast",
        "🌱 Expert Agro Advice",
        "📈 Market & Yield",
    ])
    with tab1:
        _render_kv_grid(result.get("Farmer Info", {}))
    with tab2:
        _render_kv_grid(w_res)
    with tab3:
        _render_kv_grid(result.get("Expert Advice", {}))
    with tab4:
        _render_kv_grid(m_res)

with st.expander("🗂️ Recent Advisory History (SQLite Audit Log)", expanded=False):
    recent_rows = get_recent_interactions(limit=5)
    if recent_rows:
        _safe_dataframe(pd.DataFrame(recent_rows))
    else:
        st.caption("No advisories logged in this session yet. Click Generate Farming Advice above to record one.")
