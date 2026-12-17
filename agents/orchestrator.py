from agents.weather_agent import get_weather_forecast
from agents.expert_agent import get_agro_advice
from agents.market_agent import get_market_insights
from utils.llm_utils import generate_llm_advice


def orchestrate_response(
    farmer_context=None,
    question="",
    language="English",
    provider_override="Auto",
    api_key_override="",
    quick_qa=False,
):
    farmer = farmer_context or {
        "Name": "Ramesh",
        "Location": "Tamil Nadu",
        "Crop": "Rice",
        "SoilType": "Clay",
        "Season": "Kharif",
        "Irrigation": "Canal",
    }

    weather_info = get_weather_forecast(
        region=farmer.get("Location", "Unknown"),
        season=farmer.get("Season", "Rabi"),
    )

    agro_info = get_agro_advice(
        crop=farmer.get("Crop", "Wheat"),
        soil_type=farmer.get("SoilType", "Loamy"),
        irrigation=farmer.get("Irrigation", "Drip"),
        season=farmer.get("Season", "Rabi"),
    )

    market_info = get_market_insights(
        crop=farmer.get("Crop", "Wheat"),
        region=farmer.get("Location", "Unknown"),
    )

    area_line = f"- Land Area: {farmer.get('AreaAcres')} acres\n" if farmer.get("AreaAcres") else ""
    question_block = f"\nFarmer Question: {question.strip()}\n" if question and str(question).strip() else ""

    if quick_qa and question and str(question).strip():
        prompt = f"""
Farmer Details:
- Name: {farmer.get('Name', 'Unknown')}
- Crop: {farmer.get('Crop', 'Unknown')}
- Location: {farmer.get('Location', 'Unknown')}
- Soil Type: {farmer.get('SoilType', 'Unknown')}
- Irrigation: {farmer.get('Irrigation', 'Unknown')}
- Season: {farmer.get('Season', 'Unknown')}
{area_line}
Weather Forecast:
{weather_info}

Expert Advice:
{agro_info}

Market Trends:
{market_info}

Farmer Voice/Text Question: "{question.strip()}"

Provide a clear, direct, practical answer to the farmer's question above tailored to their crop, soil, live weather, and market conditions (using concise actionable bullets).
"""
    else:
        prompt = f"""
Farmer Details:
- Name: {farmer.get('Name', 'Unknown')}
- Crop: {farmer.get('Crop', 'Unknown')}
- Location: {farmer.get('Location', 'Unknown')}
- Soil Type: {farmer.get('SoilType', 'Unknown')}
- Irrigation: {farmer.get('Irrigation', 'Unknown')}
- Season: {farmer.get('Season', 'Unknown')}
{area_line}{question_block}
Weather Forecast:
{weather_info}

Expert Advice:
{agro_info}

Market Trends:
{market_info}

Based on the above information, please provide a clear, practical plan covering:
{"0. Direct answer to the Farmer Question first" if question_block else ""}
1. Personalized farming recommendations (nutrient dosage, soil health, seed & irrigation schedule)
2. Potential risks to watch for (weather & pests)
3. Suggested actions & disease control for the current season
4. Market strategy advice
"""

    response = generate_llm_advice(
        prompt,
        context={
            "farmer": farmer,
            "weather": weather_info,
            "agro": agro_info,
            "market": market_info,
        },
        question=question,
        language=language,
        provider_override=provider_override,
        api_key_override=api_key_override,
    )

    return {
        "Farmer Info": farmer,
        "Weather Forecast": weather_info,
        "Expert Advice": agro_info,
        "Market Trends": market_info,
        "LLM Response": response,
    }
