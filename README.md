# 🌾 GreenHarvest AI — AgriGPT (Multi-Agent Farming Advisor)

GreenHarvest AI is a **multi-agent agricultural advisory application** built with Streamlit, combining live city-level weather forecasts, acreage-scaled agronomy & fertilizer bag math, mandi market economics, voice Q&A (Groq Whisper + Web Speech TTS), and Vision AI leaf disease diagnosis.

> 🚀 **Live App:** [greenharvest-ai.streamlit.app](https://greenharvest-ai-dert6gb5xv7ajc2eoolxcc.streamlit.app/)  
> 📦 **GitHub Repo:** [github.com/umashankar1735/Green-Harvest-AI](https://github.com/umashankar1735/Green-Harvest-AI)

---

## 🧠 Key Features

- **State & City Live Weather (`agents/weather_agent.py`):** Geocodes the selected Indian state & city/district via Open-Meteo for real-time temperature, humidity, 3-day rain outlook, and field spray/irrigation advisories (with state-hub & seasonal fallback).
- **Acreage-Scaled Agronomy (`agents/expert_agent.py`):** Calculates crop & soil-specific NPK targets plus approximate Urea, DAP, and MOP bag weights scaled to the farmer's acreage.
- **Mandi & Yield Economics (`agents/market_agent.py`):** Benchmarks crop prices by region/state and estimates expected harvest output (quintals) and gross revenue in `₹`.
- **Voice Assistant & Multilingual TTS (`app.py`, `utils/llm_utils.py`):** Records/transcribes farmer voice queries with Groq `whisper-large-v3-turbo` (language-hinted for English, Hindi, Telugu, Tamil, Kannada, Malayalam, Marathi) and reads answers aloud in the browser.
- **Leaf Disease Vision Scanner (`utils/llm_utils.py`):** Analyzes uploaded crop/leaf photos using Groq Vision (`qwen/qwen3.8-27b`) / Gemini Vision fallback for diagnosis and treatment steps.
- **SQLite Audit Log (`utils/db_utils.py`):** Automatically records generated advisories in `data/agri_logs.db`.

---

## 📂 Project Structure

```text
green-harvest-ai/
├── .streamlit/
│   └── config.toml            # Theme primary accent color
├── agents/
│   ├── farmer_agent.py        # Preset farmer loader from CSV
│   ├── weather_agent.py       # Live Open-Meteo geocoding & forecast
│   ├── expert_agent.py        # Crop/soil agronomy, diseases & NPK math
│   ├── market_agent.py        # Mandi price & yield/revenue estimator
│   └── orchestrator.py        # Multi-agent prompt & fallback coordinator
├── data/
│   ├── farmer_advisor_dataset.csv
│   └── market_researcher_dataset.csv
├── utils/
│   ├── db_utils.py            # SQLite interaction audit logger
│   └── llm_utils.py           # Groq / Gemini / OpenRouter LLM, Whisper & Vision
├── app.py                     # Streamlit UI
├── main.py                    # CLI test entrypoint
└── requirements.txt
```

---

## 🛠️ Run Locally

1. **Clone & install dependencies:**
   ```bash
   git clone https://github.com/umashankar1735/Green-Harvest-AI.git
   cd Green-Harvest-AI
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure server API key** in `.streamlit/secrets.toml` (never commit secrets):
   ```toml
   GROQ_API_KEY = "gsk_your_groq_key_here"
   ```
   *(Optional server fallbacks: `GEMINI_API_KEY`, `OPENROUTER_API_KEY`.)*

3. **Launch the app or CLI:**
   ```bash
   streamlit run app.py
   # or
   python main.py
   ```
