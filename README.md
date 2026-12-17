# 🌾 GreenHarvest AI — AgriGPT (Multi-Agent Farming Advisor)

[![Live App](https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-059669?style=for-the-badge&logo=streamlit&logoColor=white)](https://greenharvest-ai-dert6gb5xv7ajc2eoolxcc.streamlit.app/)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Weather](https://img.shields.io/badge/Weather-Open--Meteo%20Live-0b5cab?style=for-the-badge)](https://open-meteo.com/)

GreenHarvest AI (**AgriGPT**) is a **multi-agent sustainable farming advisor** built with Streamlit, combining live city-level Open-Meteo weather forecasts, acreage-scaled NPK & fertilizer bag math, mandi market economics, voice Q&A (Groq Whisper + Web Speech TTS), and Vision AI leaf disease diagnosis.

> 🚀 **Live App:** [greenharvest-ai-dert6gb5xv7ajc2eoolxcc.streamlit.app](https://greenharvest-ai-dert6gb5xv7ajc2eoolxcc.streamlit.app/)  
> 📦 **GitHub Repo:** [github.com/umashankar1735/Green-Harvest-AI](https://github.com/umashankar1735/Green-Harvest-AI)

---

## 🧠 Key Features

- **State & City Live Weather (`agents/weather_agent.py`):** Geocodes the selected Indian state & city/district via Open-Meteo for real-time temperature, humidity, 3-day rainfall outlook, and spray/irrigation advisories (with state-hub & seasonal climate fallbacks).
- **Acreage-Scaled Agronomy (`agents/expert_agent.py`):** Calculates crop & soil-specific NPK targets plus approximate Urea, DAP, and MOP bag weights automatically scaled to the farmer's selected land area (acres).
- **Mandi & Yield Economics (`agents/market_agent.py`):** Benchmarks crop prices by region/state and estimates expected harvest output (quintals) and gross revenue in `₹`.
- **Voice Assistant & Multilingual TTS (`app.py`, `utils/llm_utils.py`):** Records and transcribes farmer voice queries with Groq `whisper-large-v3-turbo` (language-hinted for English, Hindi, Telugu, Tamil, Kannada, Malayalam, and Marathi) and reads answers aloud in the browser.
- **Leaf Disease Vision Scanner (`utils/llm_utils.py`):** Analyzes uploaded crop/leaf photos (`.png`, `.jpg`, `.jpeg`) using Groq Vision (`qwen/qwen3.8-27b`) with Gemini Vision fallback for diagnosis and treatment steps.
- **Multi-LLM Orchestration & Offline Fallback (`agents/orchestrator.py`):** Uses Groq primary inference with automatic server fallback to Google Gemini, OpenRouter, and a deterministic offline agronomic engine.
- **SQLite Audit Log (`utils/db_utils.py`):** Records generated advisories locally in `data/agri_logs.db`.

---

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| **Frontend UI** | Streamlit (responsive KPI strip, 3×2 service grid, Web Speech TTS) |
| **LLM / Voice / Vision** | Groq (`openai/gpt-oss-120b`, `whisper-large-v3-turbo`, `qwen/qwen3.8-27b`), Gemini & OpenRouter fallbacks |
| **Weather Data** | Open-Meteo Geocoding & Forecast APIs |
| **Data & Imaging** | Pandas, Pillow |
| **Storage** | SQLite (`data/agri_logs.db`), CSV datasets |

---

## 📂 Project Structure

```text
Green-Harvest-AI/
├── .streamlit/
│   └── config.toml            # Emerald theme accent config
├── agents/
│   ├── farmer_agent.py        # Preset farmer context loader
│   ├── weather_agent.py       # State/city Open-Meteo forecast & advisories
│   ├── expert_agent.py        # Crop/soil agronomy, diseases & NPK bag math
│   ├── market_agent.py        # Mandi price & yield/revenue estimator
│   └── orchestrator.py        # Multi-agent prompt & fallback coordinator
├── data/
│   ├── farmer_advisor_dataset.csv
│   └── market_researcher_dataset.csv
├── utils/
│   ├── db_utils.py            # SQLite interaction audit logger
│   └── llm_utils.py           # Groq / Gemini / OpenRouter LLM, Whisper & Vision
├── app.py                     # Streamlit web application
├── main.py                    # CLI runner
└── requirements.txt
```

---

## 🛠️ Run Locally

1. **Clone & install dependencies:**
   ```bash
   git clone https://github.com/umashankar1735/Green-Harvest-AI.git
   cd Green-Harvest-AI
   python -m venv .venv
   source .venv/bin/activate     # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure server API key** in `.streamlit/secrets.toml` *(do not commit secrets)*:
   ```toml
   GROQ_API_KEY = "gsk_your_groq_key_here"
   ```
   *(Optional server fallbacks: `GEMINI_API_KEY`, `OPENROUTER_API_KEY`.)*

3. **Launch the web app or CLI:**
   ```bash
   streamlit run app.py
   # or
   python main.py
   ```

---

## 🤝 Contributors & License

* **K. Sai Uma Shankar** — Multi-agent architecture, backend integrations & Streamlit UI
* **Harshitha** — Web app design & collaboration

Licensed under the **MIT License**.
