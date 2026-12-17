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
from agents.orchestrator import orchestrate_response
from agents.weather_agent import get_weather_forecast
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


def _render_tts_button(text, lang_label):
    clean = re.sub(r"[#*`_>|]+", " ", str(text or ""))
    clean = re.sub(r"\s+", " ", clean).strip()[:1200]
    if not clean:
        return
    lang_code = TTS_LANG_CODES.get(lang_label, "en-IN")
    components.html(
        f"""
        <div style="display:flex;gap:8px;align-items:center;font-family:sans-serif;">
          <button id="speakBtn" style="padding:7px 14px;border-radius:8px;border:none;background:#10b981;color:#ffffff;font-weight:700;font-size:12px;cursor:pointer;">
            🔊 Read Answer Aloud
          </button>
          <button id="stopBtn" style="padding:7px 12px;border-radius:8px;border:1px solid #475569;background:#1e293b;color:#f8fafc;font-weight:600;font-size:12px;cursor:pointer;">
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
        """,
        height=44,
    )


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

st.title("🌾 GreenHarvest AI — AgriGPT Sustainable Farming Assistant")
st.caption("Multi-agent farming advisor combining real-time Open-Meteo weather, scaled fertilizer math, AI leaf diagnosis, voice support, and mandi market intelligence.")

preset_df = pd.DataFrame()
try:
    preset_df = pd.read_csv("data/farmer_advisor_dataset.csv")
except FileNotFoundError:
    pass

# Section 1: Farmer Profile & Input Mode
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

# Live Context Preview for the 6 Dashboard Cards (scaled to farm_acres)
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

# Section 2: Card-Based Service Dashboard
st.subheader("📋 Card-Based Service Dashboard")
_e = html.escape
r1c1, r1c2, r1c3 = st.columns(3)
with r1c1:
    st.markdown(
        f'<div class="gh-card"><h4>🧪 Fertilizer Suggestions ({farm_acres:g} ac)</h4><p>{_e(live_agro_preview.get("Fertilizer", ""))}</p></div>',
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

# Section 3: Interactive Voice Assistant & AI Leaf Disease Scanner
tool_col1, tool_col2 = st.columns(2)
with tool_col1:
    with st.expander("🎙️ Voice & Question Assistant", expanded=True):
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
            if st.button("🎙️ Transcribe & Answer Voice Query", type="primary"):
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
            height=80,
            placeholder=f"e.g. Yellow spots noticed on my {selected_farmer.get('Crop')} leaves after rain — what should I do?",
        )

        if farmer_question.strip():
            if st.button("💬 Ask AgriGPT"):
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
    with st.expander("🔬 Crop Disease Scanner & Remedy Lookup", expanded=True):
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
            st.image(leaf_photo, caption=f"Uploaded sample ({selected_farmer.get('Crop')})", width=220)
            if st.button("🔬 Analyze Leaf Image with AI", type="primary"):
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

# Section 4: Primary AI Orchestration Action
st.divider()
if st.button("🚀 Generate Farming Advice", type="primary"):
    with st.spinner("Running multi-agent weather, soil, market & AI orchestration..."):
        result = orchestrate_response(
            farmer_context=selected_farmer,
            question=farmer_question,
            language=selected_language,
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
    _render_tts_button(result.get("LLM Response", ""), selected_language)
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
