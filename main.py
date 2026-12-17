from agents.farmer_agent import get_farmer_context
from agents.orchestrator import orchestrate_response
from utils.db_utils import init_db, log_interaction


def run_cli():
    print("🌾 Welcome to GreenHarvest AI (AgriGPT) - Sustainable Farming Advisor\n")
    init_db()
    farmer_context = get_farmer_context()
    result = orchestrate_response(farmer_context=farmer_context)
    log_interaction(
        result["Farmer Info"],
        result["Weather Forecast"],
        result["Expert Advice"],
        result["Market Trends"],
    )
    print("👩‍🌾 Farmer Context:", result["Farmer Info"])
    print("🌦️ Weather:", result["Weather Forecast"])
    print("🌱 Expert Advice:", result["Expert Advice"])
    print("📈 Market Trends:", result["Market Trends"])
    print("\n🤖 AI Recommendations:\n", result["LLM Response"])


if __name__ == "__main__":
    run_cli()
