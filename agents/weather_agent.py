import json
import time
import urllib.parse
import urllib.request

# Simple in-memory cache so repeated clicks in a session don't hammer Open-Meteo
_WEATHER_CACHE = {}
_CACHE_TTL_SEC = 1800

SEASONAL_FALLBACKS = {
    "Tamil Nadu": {
        "Temperature": "28-34°C",
        "Humidity": "70-80%",
        "Rainfall": "Moderate to heavy",
        "Forecast": "Warm coastal/delta conditions with intermittent seasonal showers",
        "Advisory": "Ensure bund drainage channels are clear against waterlogging in low-lying fields.",
    },
    "Punjab": {
        "Temperature": "18-28°C",
        "Humidity": "40-60%",
        "Rainfall": "Light to moderate",
        "Forecast": "Semi-arid alluvial plains weather with mild night cooling",
        "Advisory": "Schedule irrigation during morning/evening hours to reduce evapotranspiration.",
    },
    "Kerala": {
        "Temperature": "26-32°C",
        "Humidity": "75-85%",
        "Rainfall": "Heavy",
        "Forecast": "Humid tropical belt with frequent rainfall bursts",
        "Advisory": "Watch closely for fungal leaf spot due to high humidity; avoid spraying just before rain.",
    },
    "Andhra Pradesh": {
        "Temperature": "27-35°C",
        "Humidity": "62-78%",
        "Rainfall": "Moderate",
        "Forecast": "Warm tropical climate with coastal moisture",
        "Advisory": "Maintain mulch layer around root zones during afternoon heat.",
    },
    "Telangana": {
        "Temperature": "25-36°C",
        "Humidity": "45-68%",
        "Rainfall": "Light to moderate",
        "Forecast": "Deccan plateau conditions with warm afternoons",
        "Advisory": "Prefer drip/mulching to conserve subsoil moisture between irrigations.",
    },
    "Maharashtra": {
        "Temperature": "24-35°C",
        "Humidity": "48-72%",
        "Rainfall": "Moderate",
        "Forecast": "Warm plateau conditions with seasonal cloud cover",
        "Advisory": "Check black soil drainage during heavy spells to avoid root hypoxia.",
    },
    "Karnataka": {
        "Temperature": "22-32°C",
        "Humidity": "55-76%",
        "Rainfall": "Moderate",
        "Forecast": "Mild highland and transition-belt weather",
        "Advisory": "Monitor humidity spikes for early blight or powdery mildew.",
    },
    "Uttar Pradesh": {
        "Temperature": "20-33°C",
        "Humidity": "50-70%",
        "Rainfall": "Light to moderate",
        "Forecast": "Gangetic plains conditions with warm days",
        "Advisory": "Split nitrogen top-dressing after light irrigation for better uptake.",
    },
}

_WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


def _fetch_json(url, timeout=5):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "GreenHarvest-AI/1.0 (https://github.com/umashankar1735/Green-Harvest-AI)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _derive_weather_advisory(temp_c, humidity_pct, precip_mm, rain_prob):
    notes = []
    if rain_prob >= 60 or precip_mm >= 10:
        notes.append("High rain likelihood — delay foliar pesticide/fertilizer spraying and clear field drainage.")
    elif precip_mm > 0:
        notes.append("Light rain expected — hold irrigation temporarily to avoid waterlogging.")
    if humidity_pct >= 78:
        notes.append("High humidity raises fungal/blight risk; inspect lower leaves and ensure spacing/airflow.")
    if temp_c >= 35:
        notes.append("High daytime heat — schedule irrigation early morning or late evening to cut evaporation.")
    elif temp_c <= 10:
        notes.append("Low temperature risk — protect tender seedlings from cold stress or frost.")
    if not notes:
        notes.append("Favorable field conditions for scheduled fertilizer top-dressing and weeding.")
    return " ".join(notes)


STATE_CITIES = {
    "Tamil Nadu": ["Thanjavur", "Coimbatore", "Madurai", "Erode", "Tiruchirappalli", "Salem", "Vellore"],
    "Punjab": ["Ludhiana", "Amritsar", "Patiala", "Jalandhar", "Bathinda", "Moga"],
    "Kerala": ["Thrissur", "Palakkad", "Kottayam", "Kozhikode", "Alappuzha", "Idukki"],
    "Andhra Pradesh": ["Guntur", "Vijayawada", "Kurnool", "Rajahmundry", "Nellore", "Tirupati", "Anantapur"],
    "Telangana": ["Warangal", "Nizamabad", "Karimnagar", "Khammam", "Hyderabad", "Nalgonda"],
    "Maharashtra": ["Nagpur", "Nashik", "Pune", "Kolhapur", "Chhatrapati Sambhajinagar", "Solapur", "Akola"],
    "Karnataka": ["Mandya", "Mysuru", "Belagavi", "Hubballi", "Shivamogga", "Raichur", "Bengaluru"],
    "Uttar Pradesh": ["Lucknow", "Varanasi", "Meerut", "Agra", "Kanpur", "Gorakhpur", "Prayagraj"],
}

STATE_AGRI_HUBS = {
    state.lower(): f"{cities[0]}, {state}, India"
    for state, cities in STATE_CITIES.items()
}


def _fetch_open_meteo(region, season=None):
    cleaned = region.strip()
    mapped_query = STATE_AGRI_HUBS.get(cleaned.lower())
    raw_query = mapped_query or (f"{cleaned}, India" if "india" not in cleaned.lower() else cleaned)
    query = urllib.parse.quote(raw_query)
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={query}&count=5&language=en&format=json"
    geo = _fetch_json(geo_url, timeout=5)
    results = geo.get("results") or []
    if not results and "," in cleaned:
        state_part = cleaned.split(",")[-1].strip().lower()
        fallback_hub = STATE_AGRI_HUBS.get(state_part)
        if fallback_hub:
            geo = _fetch_json(
                f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(fallback_hub)}&count=5&language=en&format=json",
                timeout=5,
            )
            results = geo.get("results") or []
    if not results:
        return None

    loc = next(
        (r for r in results if str(r.get("country_code", "")).upper() == "IN"),
        results[0],
    )
    lat, lon = loc["latitude"], loc["longitude"]
    resolved_name = ", ".join(p for p in [loc.get("name"), loc.get("admin1"), loc.get("country")] if p)

    forecast_url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"
        "&timezone=auto&forecast_days=3"
    )
    data = _fetch_json(forecast_url, timeout=5)
    cur = data.get("current") or {}
    daily = data.get("daily") or {}

    temp_c = float(cur.get("temperature_2m", 28))
    humidity = float(cur.get("relative_humidity_2m", 65))
    precip_cur = float(cur.get("precipitation", 0))
    wind_kmh = float(cur.get("wind_speed_10m", 0))
    wmo = int(cur.get("weather_code", 0))

    max_temps = daily.get("temperature_2m_max") or [temp_c]
    min_temps = daily.get("temperature_2m_min") or [temp_c]
    precip_sums = daily.get("precipitation_sum") or [precip_cur]
    rain_probs = daily.get("precipitation_probability_max") or [0]

    total_3d_rain = round(sum(float(x or 0) for x in precip_sums), 1)
    max_rain_prob = int(max((x or 0) for x in rain_probs))

    return {
        "Source": f"Live Open-Meteo ({resolved_name})",
        "Temperature": f"{round(temp_c, 1)}°C (3d range: {round(min(min_temps), 1)}–{round(max(max_temps), 1)}°C)",
        "Humidity": f"{round(humidity)}%",
        "Rainfall": f"Next 3 days ~{total_3d_rain} mm (max {max_rain_prob}% rain chance)",
        "Wind": f"{round(wind_kmh, 1)} km/h",
        "Forecast": f"{_WMO_CODES.get(wmo, 'Seasonal conditions')} ({season or 'Current'} season)",
        "Advisory": _derive_weather_advisory(temp_c, humidity, total_3d_rain, max_rain_prob),
    }


def get_weather_forecast(region="Unknown", season=None):
    clean_region = (str(region or "Unknown").strip()) or "Unknown"
    cache_key = (clean_region.lower(), str(season or "").lower())

    cached = _WEATHER_CACHE.get(cache_key)
    if cached and (time.time() - cached[0]) < _CACHE_TTL_SEC:
        return cached[1]

    if clean_region.lower() != "unknown":
        try:
            live = _fetch_open_meteo(clean_region, season=season)
            if live:
                _WEATHER_CACHE[cache_key] = (time.time(), live)
                return live
        except Exception:
            pass

    for state_name, baseline in SEASONAL_FALLBACKS.items():
        if state_name.lower() == clean_region.lower() or state_name.lower() in clean_region.lower():
            fallback = dict(baseline)
            fallback["Source"] = f"Regional Climate Baseline ({clean_region})"
            if season:
                fallback["Forecast"] = baseline["Forecast"].replace("None", str(season))
            return fallback

    return {
        "Source": f"Regional Baseline ({clean_region})",
        "Temperature": "24-34°C (Seasonal)",
        "Humidity": "55-75%",
        "Rainfall": "Seasonal average",
        "Forecast": f"Typical {season or 'seasonal'} weather for {clean_region}",
        "Advisory": "Monitor local rain forecasts before irrigation or foliar spray.",
    }
