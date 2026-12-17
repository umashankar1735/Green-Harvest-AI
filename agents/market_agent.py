import pandas as pd

# Reference Indian mandi price bands when a custom crop/region isn't in CSV
REFERENCE_MARKET_PRICES = {
    "Rice": (2150, "High", "Mandi arrival steady; clean grading & <14% moisture fetches MSP+ bonus."),
    "Wheat": (2275, "High", "Strong procurement demand; dry storage avoids post-harvest discounting."),
    "Banana": (2400, "Medium", "Direct FPO / regional mandi tie-up improves margin over farm-gate sale."),
    "Cotton": (7100, "Medium", "Hold lint under moisture-free cover if CCI/mandi rates trend below MSP."),
    "Maize": (2090, "High", "Poultry & ethanol buyer demand strong; target moisture <13% before sale."),
    "Tomato": (1800, "Medium", "Highly perishable — sort Table vs Processing grade and route via morning mandi."),
    "Groundnut": (6377, "High", "Well-dried pods command strong oil-mill bids; sell through regulated e-NAM yard."),
    "Sugarcane": (3400, "High", "Deliver promptly post-harvest to mill quota to maximize sucrose recovery rate."),
}


def get_market_insights(crop, region):
    crop_str = str(crop or "").strip()
    region_str = str(region or "").strip()

    try:
        df = pd.read_csv("data/market_researcher_dataset.csv")
        match = df[
            (df["Crop"].str.lower() == crop_str.lower())
            & (df["Region"].str.lower() == region_str.lower())
        ]

        if match.empty and crop_str:
            match = df[df["Crop"].str.lower() == crop_str.lower()]

        if not match.empty:
            record = match.iloc[0]
            demand = str(record["DemandLevel"])
            return {
                "Current Price": f"₹{record['MarketPrice']}/quintal",
                "Demand Trend": demand,
                "Market Advice": str(record["Recommendation"]),
                "Price Trend": (
                    "Increasing" if demand == "High"
                    else "Stable" if demand == "Medium"
                    else "Decreasing"
                ),
            }
    except Exception:
        pass

    for ref_crop, (price, demand, advice) in REFERENCE_MARKET_PRICES.items():
        if ref_crop.lower() == crop_str.lower():
            return {
                "Current Price": f"~₹{price}/quintal (Reference Band)",
                "Demand Trend": demand,
                "Market Advice": advice,
                "Price Trend": "Increasing" if demand == "High" else "Stable",
            }

    return {
        "Current Price": "Check e-NAM / Agmarknet live quote",
        "Demand Trend": "Moderate",
        "Market Advice": f"Compare at least 2 nearby APMC mandis & FPO buyers in {region_str or 'your area'} before selling.",
        "Price Trend": "Monitor weekly",
    }
