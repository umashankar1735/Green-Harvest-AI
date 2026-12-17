import html
import pandas as pd
import streamlit as st
from agents.expert_agent import (
    get_agro_advice,
    get_crop_diseases,
    get_crop_list,
    get_irrigation_list,
    get_soil_list,
)
from agents.orchestrator import orchestrate_response
from agents.weather_agent import get_weather_forecast
from utils.db_utils import get_recent_interactions, init_db, log_interaction
from utils.llm_utils import transcribe_voice_audio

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

REGIONS = [
    "Tamil Nadu",
    "Punjab",
    "Kerala",
    "Andhra Pradesh",
    "Telangana",
    "Maharashtra",
    "Karnataka",
    "Uttar Pradesh",
    "Other (Custom City / State)",
]

SEASONS = ["Kharif", "Rabi", "Zaid"]

# Subtle card styling that adapts cleanly to Streamlit Dark & Light themes
st.markdown(
    """
    <style>
    .gh-card {
        border: 1px solid rgba(120, 140, 160, 0.28);
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 10px;
        background: rgba(16, 185, 129, 0.05);
    }
    .gh-card h4 {
        margin: 0 0 6px 0;
        font-size: 0.98rem;
    }
    .gh-card p {
        margin: 0;
        font-size: 0.86rem;
        line-height: 1.45;
        opacity: 0.9;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar Controls: Regional Language, Farm Size & Optional API Key Tester
with st.sidebar:
    st.header("⚙️ Advisory Settings")
    selected_language = st.selectbox("Preferred Language", LANGUAGES, index=0)
    farm_acres = st.number_input("Land Area (Acres)", min_value=0.25, max_value=500.0, value=2.0, step=0.5)

    st.divider()
    st.subheader("🔑 AI Provider Setup")
    provider_choice = st.selectbox(
        "LLM Provider",
        ["Auto (Secrets / Env)", "Groq (Free Tier)", "Google Gemini (Free Tier)", "OpenRouter (Free Tier)"],
    )
    user_api_key = st.text_input(
        "Temporary Session API Key (Optional)",
        type="password",
        placeholder="Paste Groq / Gemini / OpenRouter key to test live AI",
        help="Stored only in browser session memory; overrides Streamlit Secrets when provided.",
    )

    with st.expander("🔐 Architecture & API Security"):
        st.markdown(
            "- **Server-side Secrets:** Production keys remain in Streamlit Secrets (`.streamlit/secrets.toml`) / env vars and are never exposed in URLs.\n"
            "- **Live Open-Meteo Integration:** Real-time weather & 3-day rain outlook without needing extra API keys.\n"
            "- **Resilient Multi-Agent Fallback:** Uses local expert NPK, irrigation, pest, seed & mandi tables whenever no LLM key is active."
        )

st.title("🌾 GreenHarvest AI — AgriGPT Sustainable Farming Assistant")
st.caption("Multi-agent farming advisor combining real-time Open-Meteo weather, soil & crop agronomy, disease remedies, mandi insights, and Generative AI.")

# Load preset CSV dataset safely
preset_df = pd.DataFrame()
try:
    preset_df = pd.read_csv("data/farmer_advisor_dataset.csv")
except FileNotFoundError:
    pass

# Section 1: Farmer Input Mode (Existing CSV Presets OR Custom Farmer Entry)
st.subheader("👩‍🌾 Farmer Profile & Input Mode")
input_mode = st.radio(
    "Choose Profile Mode",
    ["Select Existing Farmer", "Enter New Farmer Details"],
    horizontal=True,
)

if input_mode == "Select Existing Farmer" and not preset_df.empty and "Name" in preset_df.columns:
    selected_name = st.selectbox("Select Farmer", preset_df["Name"].unique())
    selected_farmer = preset_df[preset_df["Name"] == selected_name].iloc[0].to_dict()
    selected_farmer["AreaAcres"] = farm_acres
    with st.expander("📋 Selected Farmer Details:", expanded=True):
        st.json(selected_farmer)
else:
    col1, col2, col3 = st.columns(3)
    with col1:
        custom_name = st.text_input("Farmer Name", value="Kiran")
        region_pick = st.selectbox("State / Region", REGIONS, index=0)
        custom_region = (
            st.text_input("Enter City or State", value="Guntur")
            if region_pick.startswith("Other")
            else region_pick
        )
    with col2:
        crop_options = get_crop_list() + ["Other (Custom Crop)"]
        crop_pick = st.selectbox("Crop", crop_options, index=0)
        custom_crop = (
            st.text_input("Enter Crop Name", value="Chilli")
            if crop_pick.startswith("Other")
            else crop_pick
        )
        custom_soil = st.selectbox("Soil Type", get_soil_list(), index=0)
    with col3:
        custom_season = st.selectbox("Season", SEASONS, index=0)
        custom_irrigation = st.selectbox("Irrigation Method", get_irrigation_list(), index=1)

    selected_farmer = {
        "Name": custom_name.strip() or "Farmer",
        "Location": custom_region.strip() or "Tamil Nadu",
        "Crop": custom_crop.strip() or "Rice",
        "SoilType": custom_soil,
        "Season": custom_season,
        "Irrigation": custom_irrigation,
        "AreaAcres": farm_acres,
    }
    with st.expander("📋 Custom Farmer Profile Summary", expanded=False):
        st.json(selected_farmer)

# Live context preview for Dashboard Cards
live_weather_preview = get_weather_forecast(
    region=selected_farmer.get("Location", "Unknown"),
    season=selected_farmer.get("Season", "Kharif"),
)
live_agro_preview = get_agro_advice(
    crop=selected_farmer.get("Crop", "Rice"),
    soil_type=selected_farmer.get("SoilType", "Clay"),
    irrigation=selected_farmer.get("Irrigation", "Drip"),
    season=selected_farmer.get("Season", "Kharif"),
)

# Section 2: Card-Based Service Dashboard
st.subheader("📋 Card-Based Service Dashboard")
_e = html.escape
r1c1, r1c2, r1c3 = st.columns(3)
with r1c1:
    st.markdown(
        f'<div class="gh-card"><h4>🧪 Fertilizer Suggestions</h4><p>{_e(live_agro_preview.get("Fertilizer", ""))}</p></div>',
        unsafe_allow_html=True,
    )
with r1c2:
    st.markdown(
        f'<div class="gh-card"><h4>🌱 Soil Health Tips ({_e(str(selected_farmer.get("SoilType", "")))})</h4><p>{_e(live_agro_preview.get("Soil Health", ""))}</p></div>',
        unsafe_allow_html=True,
    )
with r1c3:
    st.markdown(
        f'<div class="gh-card"><h4>🐛 Pest Control</h4><p>{_e(live_agro_preview.get("Pest Control", ""))}</p></div>',
        unsafe_allow_html=True,
    )

r2c1, r2c2, r2c3 = st.columns(3)
with r2c1:
    st.markdown(
        f'<div class="gh-card"><h4>🩺 Crop Disease Remedies</h4><p>{_e(live_agro_preview.get("Diseases & Remedies", ""))}</p></div>',
        unsafe_allow_html=True,
    )
with r2c2:
    st.markdown(
        f'<div class="gh-card"><h4>🌦️ Live Weather Update</h4><p><strong>{_e(live_weather_preview.get("Temperature", ""))}</strong> | Humidity: {_e(live_weather_preview.get("Humidity", ""))}<br/>{_e(live_weather_preview.get("Advisory", ""))}</p></div>',
        unsafe_allow_html=True,
    )
with r2c3:
    st.markdown(
        f'<div class="gh-card"><h4>🌾 Seed Selection Help</h4><p>{_e(live_agro_preview.get("Recommended Seeds", ""))}</p></div>',
        unsafe_allow_html=True,
    )

# Section 3: Voice Input & Crop Disease Scanner Interactive Tools
tool_col1, tool_col2 = st.columns(2)
with tool_col1:
    with st.expander("🎙️ Voice & Question Assistant", expanded=True):
        if "farmer_question" not in st.session_state:
            st.session_state["farmer_question"] = ""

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
            if st.button("📝 Transcribe Voice Query"):
                transcript, v_err = transcribe_voice_audio(
                    audio_bytes,
                    filename=audio_name,
                    override_key=user_api_key if ("auto" in provider_choice.lower() or "groq" in provider_choice.lower()) else "",
                )
                if transcript:
                    st.session_state["farmer_question"] = transcript
                    st.success(f"Transcribed: {transcript}")
                else:
                    st.warning(f"Could not transcribe audio automatically ({v_err}). You can type your question below.")

        farmer_question = st.text_area(
            "Ask a specific crop, fertilizer, pest, or mandi question (optional)",
            key="farmer_question",
            height=80,
            placeholder=f"e.g. Yellow spots noticed on my {selected_farmer.get('Crop')} leaves after rain — what should I do?",
        )

with tool_col2:
    with st.expander("🔬 Crop Disease Scanner & Remedy Lookup", expanded=True):
        crop_diseases = get_crop_diseases(selected_farmer.get("Crop"))
        disease_names = list(crop_diseases.keys())
        selected_symptom = st.selectbox(
            f"Select observed symptom / disease for {selected_farmer.get('Crop')}",
            disease_names,
        )
        leaf_photo = st.file_uploader(
            "Upload affected crop / leaf image (optional preview)",
            type=["png", "jpg", "jpeg"],
        )
        if leaf_photo is not None:
            st.image(leaf_photo, caption=f"Uploaded sample ({selected_farmer.get('Crop')})", width=220)
        if selected_symptom:
            st.info(f"**Recommended Treatment ({selected_symptom}):** {crop_diseases[selected_symptom]}")

# Section 4: Primary AI Orchestration Action
st.divider()
if st.button("🚀 Generate Farming Advice", type="primary"):
    with st.spinner("Running multi-agent weather, soil, market & AI orchestration..."):
        result = orchestrate_response(
            farmer_context=selected_farmer,
            question=farmer_question,
            language=selected_language,
            provider_override=provider_choice,
            api_key_override=user_api_key,
        )
        try:
            log_interaction(
                result["Farmer Info"],
                result["Weather Forecast"],
                result["Expert Advice"],
                result["Market Trends"],
            )
        except Exception:
            pass

    w_res = result.get("Weather Forecast", {})
    m_res = result.get("Market Trends", {})

    mcol1, mcol2, mcol3, mcol4 = st.columns(4)
    mcol1.metric("Temperature", w_res.get("Temperature", "N/A").split("(")[0].strip())
    mcol2.metric("Humidity", w_res.get("Humidity", "N/A"))
    mcol3.metric("Market Price", m_res.get("Current Price", "N/A").split("(")[0].strip())
    mcol4.metric("Demand Trend", m_res.get("Demand Trend", "N/A"))

    st.subheader("🤖 AI Recommendations")
    st.markdown(result.get("LLM Response", ""))
    llm_status = st.session_state.get("llm_status")
    if llm_status:
        st.caption(llm_status)

    tab1, tab2, tab3, tab4 = st.tabs([
        "👨‍🌾 Farmer Context",
        "🌦️ Weather Forecast",
        "🌱 Expert Agro Advice",
        "📈 Market Trends",
    ])
    with tab1:
        st.json(result.get("Farmer Info", {}))
    with tab2:
        st.json(w_res)
    with tab3:
        st.json(result.get("Expert Advice", {}))
    with tab4:
        st.json(m_res)

with st.expander("🗂️ Recent Advisory History (SQLite Audit Log)", expanded=False):
    recent_rows = get_recent_interactions(limit=5)
    if recent_rows:
        st.dataframe(pd.DataFrame(recent_rows), use_container_width=True)
    else:
        st.caption("No advisories logged in this session yet. Click Generate Farming Advice above to record one.")
