import pandas as pd

# Reference Indian mandi price bands & average yields (quintals / acre)
REFERENCE_MARKET_PRICES = {
    "Rice": (2150, 22, "High", "Mandi arrival steady; clean grading & <14% moisture fetches MSP+ bonus."),
    "Wheat": (2275, 18, "High", "Strong procurement demand; dry storage avoids post-harvest discounting."),
    "Banana": (2400, 120, "Medium", "Direct FPO / regional mandi tie-up improves margin over farm-gate sale."),
    "Cotton": (7100, 9, "Medium", "Hold lint under moisture-free cover if CCI/mandi rates trend below MSP."),
    "Maize": (2090, 24, "High", "Poultry & ethanol buyer demand strong; target moisture <13% before sale."),
    "Tomato": (1800, 110, "Medium", "Highly perishable — sort Table vs Processing grade and route via morning mandi."),
    "Groundnut": (6377, 11, "High", "Well-dried pods command strong oil-mill bids; sell through regulated e-NAM yard."),
    "Sugarcane": (340, 380, "High", "Deliver promptly post-harvest to mill quota to maximize sucrose recovery rate (~₹340/q FRP)."),
}


def _yield_estimate(crop_str, unit_price, area_acres):
    if not area_acres or not unit_price:
        return None
    acres = max(0.25, float(area_acres))
    q_per_ac = 18
    for ref_crop, (_, q_ac, _, _) in REFERENCE_MARKET_PRICES.items():
        if ref_crop.lower() == crop_str.lower():
            q_per_ac = q_ac
            break
    est_q = round(q_per_ac * acres)
    est_rev = round(est_q * float(unit_price))
    return f"~{est_q} quintals (Est. Gross Revenue: ₹{est_rev:,} for {acres:g} ac)"


def get_market_insights(crop, region, area_acres=None):
    crop_str = str(crop or "").strip()
    region_str = str(region or "").strip()

    try:
        df = pd.read_csv("data/market_researcher_dataset.csv")
        match = df[
            (df["Crop"].str.lower() == crop_str.lower())
            & (df["Region"].str.lower() == region_str.lower())
        ]

        if match.empty and crop_str and region_str:
            reg_lower = region_str.lower()
            state_mask = [
                (str(c).strip().lower() == crop_str.lower())
                and (str(r).strip().lower() in reg_lower)
                for c, r in zip(df["Crop"], df["Region"])
            ]
            if any(state_mask):
                match = df[state_mask]

        if match.empty and crop_str:
            match = df[df["Crop"].str.lower() == crop_str.lower()]

        if not match.empty:
            record = match.iloc[0]
            demand = str(record["DemandLevel"])
            price_num = float(record["MarketPrice"])
            res = {
                "Current Price": f"₹{record['MarketPrice']}/quintal",
                "Demand Trend": demand,
                "Market Advice": str(record["Recommendation"]),
                "Price Trend": (
                    "Increasing" if demand == "High"
                    else "Stable" if demand == "Medium"
                    else "Decreasing"
                ),
            }
            est = _yield_estimate(crop_str, price_num, area_acres)
            if est:
                res["Estimated Harvest Output"] = est
            return res
    except Exception:
        pass

    for ref_crop, (price, _, demand, advice) in REFERENCE_MARKET_PRICES.items():
        if ref_crop.lower() == crop_str.lower():
            res = {
                "Current Price": f"~₹{price}/quintal (Reference Band)",
                "Demand Trend": demand,
                "Market Advice": advice,
                "Price Trend": "Increasing" if demand == "High" else "Stable",
            }
            est = _yield_estimate(crop_str, price, area_acres)
            if est:
                res["Estimated Harvest Output"] = est
            return res

    return {
        "Current Price": "Check e-NAM / Agmarknet live quote",
        "Demand Trend": "Moderate",
        "Market Advice": f"Compare at least 2 nearby APMC mandis & FPO buyers in {region_str or 'your area'} before selling.",
        "Price Trend": "Monitor weekly",
    }
