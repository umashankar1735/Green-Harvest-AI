import base64
import io
import json
import os
import re
import urllib.error
import urllib.request
import streamlit as st
from groq import Groq

GROQ_MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]

GROQ_VISION_MODELS = [
    "qwen/qwen3.8-27b",
    "meta-models/muse-spark-open",
]

GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]

OPENROUTER_MODELS = [
    "meta-llama/llama-3.3-70b-instruct:free",
    "openai/gpt-oss-20b:free",
    "google/gemma-3-27b-it:free",
]

WHISPER_ISO_CODES = {
    "English": "en",
    "Hindi (हिन्दी)": "hi",
    "Telugu (తెలుగు)": "te",
    "Tamil (தமிழ்)": "ta",
    "Kannada (ಕನ್ನಡ)": "kn",
    "Malayalam (മലയാളം)": "ml",
    "Marathi (मराठी)": "mr",
}


def _get_secret(key_name):
    env_val = (os.environ.get(key_name) or "").strip()
    if env_val:
        return env_val
    try:
        secret_val = st.secrets.get(key_name)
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
    text = re.sub(r"(gsk_|AIza|sk-or-)[A-Za-z0-9_-]+", "[REDACTED]", text)
    return text[:180]


def _clean_text(val, default):
    if val is None or (isinstance(val, float) and val != val):
        return default
    text = str(val).strip()
    return text if text else default


def _prepare_image_b64(image_bytes):
    """Resize oversized uploads and return (base64_str, mime_type)."""
    try:
        from PIL import Image

        with Image.open(io.BytesIO(image_bytes)) as img:
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (255, 255, 255))
                bg.paste(rgba, mask=rgba.split()[3])
                img = bg
            else:
                img = img.convert("RGB")
            img.thumbnail((1024, 1024))
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=85, optimize=True)
            return base64.b64encode(buf.getvalue()).decode("ascii"), "image/jpeg"
    except Exception:
        return base64.b64encode(image_bytes).decode("ascii"), "image/jpeg"


def _build_structured_fallback(context=None, question="", language="English"):
    """Build deterministic multi-agent farming advice when no live LLM key responds."""
    ctx = context or {}
    farmer = ctx.get("farmer") or {}
    weather = ctx.get("weather") or {}
    agro = ctx.get("agro") or {}
    market = ctx.get("market") or {}

    name = _clean_text(farmer.get("Name"), "Farmer")
    crop = _clean_text(farmer.get("Crop"), "Crop")
    location = _clean_text(farmer.get("Location"), "Region")
    soil = _clean_text(farmer.get("SoilType"), "Loamy")
    season = _clean_text(farmer.get("Season"), "Current Season")
    irrigation = _clean_text(farmer.get("Irrigation"), "Standard")

    fertilizer = _clean_text(agro.get("Fertilizer"), "Follow balanced NPK dosage based on soil test.")
    soil_health = _clean_text(agro.get("Soil Health"), "Incorporate decomposed FYM or vermicompost.")
    water_mgmt = _clean_text(agro.get("Water Management"), "Irrigate based on soil moisture retention.")
    pest_ctrl = _clean_text(agro.get("Pest Control"), "Scout leaves weekly for early pest activity.")
    diseases = _clean_text(agro.get("Diseases & Remedies"), "Maintain field sanitation and drainage.")
    seeds = _clean_text(agro.get("Recommended Seeds"), "Use certified region-adapted seeds.")
    general_advice = _clean_text(agro.get("General Advice"), "Maintain field drainage and spacing.")

    temp = _clean_text(weather.get("Temperature"), "Seasonal range")
    humidity = _clean_text(weather.get("Humidity"), "Seasonal humidity")
    rainfall = _clean_text(weather.get("Rainfall"), "Moderate")
    advisory = _clean_text(weather.get("Advisory"), "Monitor local weather updates before spraying.")

    price = _clean_text(market.get("Current Price"), "Check mandi rate")
    demand = _clean_text(market.get("Demand Trend"), "Steady")
    trend = _clean_text(market.get("Price Trend"), "Stable")
    market_advice = _clean_text(market.get("Market Advice"), "Compare local mandi and FPO rates before sale.")
    harvest_est = market.get("Estimated Harvest Output")

    harvest_line = f"- **Estimated Output:** {harvest_est}\n" if harvest_est else ""
    question_line = (
        f"### Query Response: _{question.strip()}_\n"
        f"- Apply the soil, pest, and disease guidance below specifically tailored to **{crop}** on **{soil}** soil under **{season}** weather ({temp}, {humidity} humidity).\n\n"
        if question and str(question).strip()
        else ""
    )
    lang_note = (
        f"\n\n> *Note: Direct {language} translation requires an active server LLM key; structured data-backed guidance is shown below.*"
        if language and not language.startswith("English")
        else ""
    )

    return (
        f"{question_line}"
        f"### 1. Personalized Farming Recommendations ({name} — {crop})\n"
        f"- **Fertilizer Suggestions ({soil} Soil):** {fertilizer}\n"
        f"- **Soil Health Care:** {soil_health}\n"
        f"- **Water & Irrigation ({irrigation}):** {water_mgmt}\n"
        f"- **Seed Selection & Sowing:** {seeds} | {general_advice}\n\n"
        f"### 2. Potential Risks to Watch ({location})\n"
        f"- **Weather Outlook:** Temp {temp} | Humidity {humidity} | Rain: {rainfall}\n"
        f"- **Field Weather Advisory:** {advisory}\n"
        f"- **Pest Pressure:** {pest_ctrl}\n\n"
        f"### 3. Suggested Actions & Disease Remedies ({season})\n"
        f"- **Key Diseases & Treatment:** {diseases}\n"
        f"- Inspect {soil.lower()} root-zone moisture before running your next {irrigation.lower()} cycle.\n"
        f"- Schedule basal/top-dress nutrients only during dry weather windows.\n\n"
        f"### 4. Market Strategy Advice\n"
        f"- **Current Price:** {price} | **Demand:** {demand} ({trend} trend)\n"
        f"{harvest_line}"
        f"- **Strategy:** {market_advice}"
        f"{lang_note}"
    )


def _call_groq(prompt, api_key, system_prompt):
    client = Groq(api_key=api_key)
    last_err = "No Groq models succeeded"
    for model in GROQ_MODELS:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
            )
            content = response.choices[0].message.content
            if content and content.strip():
                return content, f"Live AI active via Groq (`{model}`)", None
        except Exception as err:
            last_err = f"{model} -> {_sanitize_error(err)}"
    return None, None, last_err


def _call_gemini(prompt, api_key, system_prompt):
    last_err = "No Gemini models succeeded"
    combined_prompt = f"{system_prompt}\n\n{prompt}"
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": combined_prompt}]}],
            "generationConfig": {"temperature": 0.6},
        }).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            parts = (((body.get("candidates") or [{}])[0]).get("content") or {}).get("parts") or []
            text = "".join(p.get("text", "") for p in parts).strip()
            if text:
                return text, f"Live AI active via Google Gemini (`{model}`)", None
        except urllib.error.HTTPError as err:
            err_body = err.read().decode("utf-8", "replace")[:140]
            last_err = f"{model} -> HTTP {err.code}: {re.sub(r'AIza[A-Za-z0-9_-]+', '[REDACTED]', err_body)}"
        except Exception as err:
            last_err = f"{model} -> {_sanitize_error(err)}"
    return None, None, last_err


def _call_openrouter(prompt, api_key, system_prompt):
    last_err = "No OpenRouter models succeeded"
    for model in OPENROUTER_MODELS:
        payload = json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.6,
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=18) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            text = (((body.get("choices") or [{}])[0]).get("message") or {}).get("content", "").strip()
            if text:
                return text, f"Live AI active via OpenRouter (`{model}`)", None
        except urllib.error.HTTPError as err:
            err_body = err.read().decode("utf-8", "replace")[:140]
            last_err = f"{model} -> HTTP {err.code}: {err_body}"
        except Exception as err:
            last_err = f"{model} -> {_sanitize_error(err)}"
    return None, None, last_err


def transcribe_voice_audio(audio_bytes, filename="query.wav", language="English"):
    """Transcribe voice input with Groq Whisper when GROQ_API_KEY is active."""
    key = _get_secret("GROQ_API_KEY")
    if not key:
        return None, "Voice transcription requires GROQ_API_KEY configured on the server."
    try:
        client = Groq(api_key=key)
        iso_lang = WHISPER_ISO_CODES.get(language, "en")
        transcription = client.audio.transcriptions.create(
            file=(filename, audio_bytes),
            model="whisper-large-v3-turbo",
            language=iso_lang,
        )
        text = getattr(transcription, "text", None) or str(transcription)
        return text.strip(), None
    except Exception as err:
        return None, _sanitize_error(err)


def analyze_leaf_image(image_bytes, crop="Crop", soil="Loamy", location="India", language="English", symptom_hint=""):
    """Analyze an uploaded crop/leaf photo with Groq Vision or Gemini Vision."""
    b64_data, mime = _prepare_image_b64(image_bytes)
    prompt = (
        f"You are an expert agricultural plant pathologist (GreenHarvest AI). Respond in {language or 'English'}.\n"
        f"Crop selected: {crop} | Soil: {soil} | Region: {location}\n"
        + (f"Farmer noted symptom hint: {symptom_hint}\n" if symptom_hint else "")
        + "\nInspect the uploaded image carefully:\n"
        "1. First verify whether this is actually a plant/crop/leaf photo. If not, clearly explain what appears and ask for a clear close-up leaf photo.\n"
        "2. If it is a crop/leaf, identify visible health indicators (fungal lesions, rust pustules, chlorosis/yellowing, viral leaf curl, pest chewing, or healthy foliage).\n"
        "3. State the likely issue or deficiency clearly, plus immediate organic/biological & chemical remedy steps and prevention tips."
    )

    groq_key = _get_secret("GROQ_API_KEY")
    last_err = None
    if groq_key:
        client = Groq(api_key=groq_key)
        for model in GROQ_VISION_MODELS:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64_data}"}},
                            ],
                        }
                    ],
                    temperature=0.3,
                )
                text = (response.choices[0].message.content or "").strip()
                if text:
                    return text, f"Vision AI analysis via Groq (`{model}`)"
            except Exception as err:
                last_err = f"Groq {model} -> {_sanitize_error(err)}"

    gemini_key = _get_secret("GEMINI_API_KEY")
    if gemini_key:
        for model in GEMINI_MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"
            payload = json.dumps({
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {"inlineData": {"mimeType": mime, "data": b64_data}},
                    ]
                }],
                "generationConfig": {"temperature": 0.3},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=18) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                parts = (((body.get("candidates") or [{}])[0]).get("content") or {}).get("parts") or []
                text = "".join(p.get("text", "") for p in parts).strip()
                if text:
                    return text, f"Vision AI analysis via Google Gemini (`{model}`)"
            except Exception as err:
                last_err = f"Gemini {model} -> {_sanitize_error(err)}"

    return None, f"Vision model unavailable ({last_err or 'No vision-enabled API key configured'})."


def generate_llm_advice(prompt, context=None, question="", language="English"):
    system_prompt = (
        "You are AgriGPT (GreenHarvest AI), a practical sustainable farming advisor for Indian agriculture. "
        f"Respond in {language or 'English'}. "
        "Give concise, structured, actionable recommendations tailored to the farmer's crop, soil, season, "
        "irrigation method, land size, live weather forecast, pest/disease risks, and mandi market strategy."
    )

    providers_to_try = []
    for label, fn, env_name in [
        ("Groq", _call_groq, "GROQ_API_KEY"),
        ("Gemini", _call_gemini, "GEMINI_API_KEY"),
        ("OpenRouter", _call_openrouter, "OPENROUTER_API_KEY"),
    ]:
        k = _get_secret(env_name)
        if k:
            providers_to_try.append((label, fn, k))

    if not providers_to_try:
        _set_llm_status("Offline agronomic engine active (server API key not configured).")
        return _build_structured_fallback(context, question=question, language=language)

    errors = []
    for label, fn, key in providers_to_try:
        content, status_msg, err = fn(prompt, key, system_prompt)
        if content:
            _set_llm_status(status_msg)
            return content
        if err:
            errors.append(f"{label}: {err}")

    _set_llm_status(f"Offline agronomic engine active ({' | '.join(errors)})")
    return _build_structured_fallback(context, question=question, language=language)
