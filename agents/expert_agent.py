CROP_KNOWLEDGE = {
    "Rice": {
        "default_soil": "Clay",
        "Fertilizer": {
            "Clay": "Apply 60 kg N, 30 kg P2O5, and 30 kg K2O per acre (split N into 3 doses).",
            "Loamy": "Apply 80 kg N, 40 kg P2O5, and 40 kg K2O per acre + 10 kg ZnSO4 if deficient.",
            "default": "Apply 65 kg N, 30 kg P2O5, 30 kg K2O per acre with basal organic compost.",
        },
        "Water Management": "Maintain 2-5 cm standing water during vegetative phase; adopt Alternate Wetting & Drying (AWD) to save 20-30% water.",
        "Pest Control": "Monitor with pheromone traps for yellow stem borer and leaf folder; apply neem oil (3 ml/L) at early stage.",
        "Diseases & Remedies": {
            "Blast (Spindle spots on leaves)": "Drain excess standing water, avoid excess nitrogen, spray Tricyclazole 75 WP (0.6 g/L) at early lesion stage.",
            "Bacterial Leaf Blight": "Avoid clipping seedling tips, balance potash dosage, use Streptocycline + Copper Oxychloride only on severe spread.",
            "Brown Spot": "Seed treatment with Pseudomonas fluorescens (10 g/kg) and foliar Zinc Sulphate correction.",
        },
        "Seeds": "Kharif lowlands: BPT-5204 (Samba Mahsuri), MTU-1010, or Swarna-Sub1 (flood-tolerant).",
        "General Advice": "Transplant 21-28 day healthy seedlings at 20x15 cm spacing for proper airflow.",
    },
    "Wheat": {
        "default_soil": "Loamy",
        "Fertilizer": {
            "Loamy": "Apply 120 kg N, 60 kg P2O5, and 40 kg K2O per acre (50% N basal, 50% at CRI irrigation).",
            "Clay": "Apply 100 kg N, 50 kg P2O5, and 35 kg K2O per acre with well-decomposed FYM.",
            "default": "Apply 110 kg N, 55 kg P2O5, and 40 kg K2O per acre with basal phosphorus.",
        },
        "Water Management": "Irrigate at critical stages: Crown Root Initiation (21 DAS), tillering, flowering, and milky grain stage.",
        "Pest Control": "Monitor for aphids and termites; release Coccinella predators or apply neem-based bio-spray if colony rises.",
        "Diseases & Remedies": {
            "Yellow / Stripe Rust": "Grow resistant varieties (HD-3226 / DBW-187); spray Propiconazole 25 EC (1 ml/L) on initial yellow pustules.",
            "Powdery Mildew": "Avoid dense sowing; dust wettable sulphur (2 g/L) under cool humid weather.",
            "Loose Smut": "Hot-water or Carboxin seed treatment prior to Rabi sowing.",
        },
        "Seeds": "Rabi zone: HD-3226, DBW-187, PBW-824 (high rust-resistance & heat tolerance).",
        "General Advice": "Timely Nov sowing reduces terminal heat damage during grain filling.",
    },
    "Banana": {
        "default_soil": "Loamy",
        "Fertilizer": {
            "Sandy": "Apply 200 g N, 60 g P2O5, and 300 g K2O per plant per cycle in 6 split fertigation doses.",
            "Loamy": "Apply 180 g N, 50 g P2O5, and 250 g K2O per plant + 10 kg compost per pit.",
            "default": "Apply 200 g N, 60 g P2O5, and 280 g K2O per plant supplemented with micronutrients.",
        },
        "Water Management": "Drip irrigation (15-20 L/plant/day) with 5-7 cm organic mulch around basin to stabilize moisture.",
        "Pest Control": "Clean corm planting & pheromone trapping for banana pseudostem weevil.",
        "Diseases & Remedies": {
            "Sigatoka Leaf Spot": "Prune severely infected older leaves; spray Carbendazim + Mancozeb or mineral oil emulsion.",
            "Panama Wilt (Fusarium)": "Uproot infected clumps, drench pits with Trichoderma viride enriched neem cake, avoid water movement across rows.",
            "Bunchy Top Virus": "Control banana aphids rigorously and rogue virus-infected suckers immediately.",
        },
        "Seeds": "Tissue-culture Grand Naine (G9), Poovan, or Red Banana (certified disease-free).",
        "General Advice": "Provide bamboo/pole propping before bunch emergence and retain 1 healthy follower sucker.",
    },
    "Cotton": {
        "default_soil": "Black",
        "Fertilizer": {
            "Black": "Apply 80 kg N, 40 kg P2O5, and 40 kg K2O per acre + foliar 2% DAP at flowering.",
            "default": "Apply 75 kg N, 40 kg P2O5, 40 kg K2O per acre + boron spray at boll development.",
        },
        "Water Management": "Sensitive to waterlogging; furrow or drip irrigation at squaring, peak flowering, and boll formation.",
        "Pest Control": "Install yellow sticky traps for whitefly & pheromone traps for pink bollworm.",
        "Diseases & Remedies": {
            "Leaf Curl Virus": "Control whitefly vector early and remove weed hosts around bunds.",
            "Alternaria Leaf Blight": "Foliar spray of Mancozeb (2.5 g/L) at initial concentric spot appearance.",
        },
        "Seeds": "Bt hybrid suitable for soil depth or Desi drought-hardy lines for rainfed pockets.",
        "General Advice": "Nip terminal buds at 90-100 days if vegetative growth becomes excessive.",
    },
    "Maize": {
        "default_soil": "Loamy",
        "Fertilizer": {
            "Loamy": "Apply 100 kg N, 50 kg P2O5, and 40 kg K2O per acre in 3 splits (basal, knee-high, tasseling).",
            "default": "Apply 90 kg N, 45 kg P2O5, and 35 kg K2O per acre + Zinc Sulphate if leaves show striping.",
        },
        "Water Management": "Critical irrigation at knee-high, silking, and cob-filling stages; avoid standing water >24h.",
        "Pest Control": "Inspect leaf whorls weekly for Fall Armyworm; apply Beauveria bassiana or neem kernel extract (5%).",
        "Diseases & Remedies": {
            "Turcicum Leaf Blight": "Remove crop debris post-harvest and spray Mancozeb if blight lesions appear below cob leaf.",
            "Downy Mildew": "Treat seeds with Metalaxyl (4 g/kg) before sowing.",
        },
        "Seeds": "DHM-117, HQPM-1, or drought-tolerant single-cross hybrids matching rainfall duration.",
        "General Advice": "Maintain 60x20 cm ridge planting for strong root anchorage and drainage.",
    },
    "Tomato": {
        "default_soil": "Loamy",
        "Fertilizer": {
            "Loamy": "Apply 80 kg N, 60 kg P2O5, 60 kg K2O + Calcium Nitrate during fruit set to stop blossom-end rot.",
            "default": "Apply balanced NPK (75:50:55 kg/acre) plus farmyard manure and boron.",
        },
        "Water Management": "Consistent drip schedule; irregular watering triggers fruit cracking and blossom-end rot.",
        "Pest Control": "Use yellow sticky cards for whitefly/thrips and pheromone traps for fruit borer (Helicoverpa).",
        "Diseases & Remedies": {
            "Early Blight": "Stake plants off soil, mulch, and spray Chlorothalonil or Copper fungicide under cool damp weather.",
            "Leaf Curl Virus": "Raise seedlings under 40-mesh insect net and rogue infected plants early.",
        },
        "Seeds": "Arka Rakshak (triple disease-resistant) or Pusa Ruby depending on fresh market vs processing.",
        "General Advice": "Stake vines to 1.2 m trellises to reduce soil-borne rot and double marketable grade.",
    },
    "Groundnut": {
        "default_soil": "Sandy",
        "Fertilizer": {
            "Sandy": "Apply 20 kg N, 40 kg P2O5, 30 kg K2O + 200 kg Gypsum/acre at pegging for filled pods.",
            "default": "Apply starter 20:40:30 NPK + Rhizobium seed inoculation + Gypsum top-dressing at 35 DAS.",
        },
        "Water Management": "Critical moisture needed during flowering, peg penetration, and pod filling; stop irrigation 10 days pre-harvest.",
        "Pest Control": "Monitor leaf miner & red hairy caterpillar; use light traps at monsoon onset.",
        "Diseases & Remedies": {
            "Tikka Leaf Spot": "Spray Carbendazim + Mancozeb if spots spread rapidly on lower canopy.",
            "Collar Rot": "Trichoderma seed treatment (4 g/kg) prior to sowing.",
        },
        "Seeds": "TMV-7, Kadiri-6, or Tag-24 depending on Kharif/Rabi moisture availability.",
        "General Advice": "Avoid heavy clay soils that harden during pegging and trap pods underground.",
    },
    "Sugarcane": {
        "default_soil": "Loamy",
        "Fertilizer": {
            "Loamy": "Apply 250 kg N, 85 kg P2O5, 110 kg K2O per ha in 3-4 split applications with trash mulching.",
            "default": "Apply balanced high-N/high-K schedule with bio-fertilizers (Acetobacter) and pressmud.",
        },
        "Water Management": "Subsurface drip + trash mulching cuts water usage by up to 40% while raising sugar recovery.",
        "Pest Control": "Release Trichogramma chilonis bio-agents against early shoot & internode borers.",
        "Diseases & Remedies": {
            "Red Rot": "Strictly select disease-free setts (avoid ratoon from infected fields); treat setts with Carbendazim.",
            "Smut": "Hot-water sett treatment (50°C for 2h) and rogue whip-like smutted shoots.",
        },
        "Seeds": "Co-86032, Co-0238, or locally tested red-rot resistant Co varieties.",
        "General Advice": "Practice earthing-up at 120-150 days and tie canes to prevent lodging.",
    },
}

SOIL_TIPS = {
    "Clay": "Incorporate gypsum or coarse compost to improve aeration and prevent root waterlogging.",
    "Loamy": "Retain balanced crumb structure with minimal tillage, cover crops, and 2-3 t/acre FYM.",
    "Sandy": "High leaching risk — apply fertilizers in smaller frequent splits and add heavy organic mulch/vermicompost.",
    "Black": "Deep-cracking Vertisol swells when wet; maintain ridge-furrow drainage and avoid tractor traffic when sticky.",
    "Red": "Usually mild-acidic and low in organic nitrogen — supplement lime where pH < 5.5 plus green manuring.",
    "Alluvial": "High natural fertility; replenish micronutrients (Zinc, Boron) after continuous paddy-wheat cycles.",
}

IRRIGATION_TIPS = {
    "Drip": "Ideal for precision fertigation; flush laterals weekly and filter source water to avoid emitter clogging.",
    "Canal": "Avoid flood over-irrigation; use level basins or alternate furrows to prevent nutrient washout.",
    "Sprinkler": "Operate during calm mornings to reduce wind drift and fungal leaf wetness overnight.",
    "Borewell": "Test electrical conductivity (salinity) seasonally and combine with straw mulching.",
    "Rainfed": "Construct contour bunds / farm ponds to capture runoff and rely on drought-hardy varieties.",
    "Manual": "Prioritize early-morning root-zone watering and mulch soil to cut moisture loss by half.",
}


CROP_NPK_PER_ACRE = {
    "Rice": (60, 30, 30),
    "Wheat": (120, 60, 40),
    "Banana": (160, 45, 220),
    "Cotton": (80, 40, 40),
    "Maize": (100, 50, 40),
    "Tomato": (80, 60, 60),
    "Groundnut": (20, 40, 30),
    "Sugarcane": (100, 35, 45),
}


def get_crop_list():
    return list(CROP_KNOWLEDGE.keys())


def get_soil_list():
    return list(SOIL_TIPS.keys())


def get_irrigation_list():
    return list(IRRIGATION_TIPS.keys())


def _match_key(mapping, value):
    val = str(value or "").strip().lower()
    for key in mapping:
        if key.lower() == val:
            return key
    return None


def _estimate_fertilizer_bags(crop_key, area_acres):
    n_ac, p_ac, k_ac = CROP_NPK_PER_ACRE.get(crop_key, (60, 30, 30))
    acres = max(0.25, float(area_acres))
    tot_n = round(n_ac * acres)
    tot_p = round(p_ac * acres)
    tot_k = round(k_ac * acres)
    dap_kg = round(tot_p / 0.46)
    mop_kg = round(tot_k / 0.60)
    rem_n = max(0, tot_n - round(dap_kg * 0.18))
    urea_kg = round(rem_n / 0.46)
    return (
        f"For {acres:g} ac total: ~{tot_n} kg N, {tot_p} kg P2O5, {tot_k} kg K2O "
        f"(approx {urea_kg} kg Urea, {dap_kg} kg DAP, {mop_kg} kg MOP)."
    )


def get_agro_advice(crop=None, soil_type=None, irrigation=None, season=None, area_acres=None):
    crop_key = _match_key(CROP_KNOWLEDGE, crop)
    soil_key = _match_key(SOIL_TIPS, soil_type) or "Loamy"
    irrig_key = _match_key(IRRIGATION_TIPS, irrigation) or "Drip"

    soil_tip = SOIL_TIPS.get(soil_key, "Add decomposed farmyard manure or vermicompost before sowing.")
    irrig_tip = IRRIGATION_TIPS.get(irrig_key, "Schedule irrigation around moisture-sensitive growth stages.")

    if crop_key:
        entry = CROP_KNOWLEDGE[crop_key]
        fert_map = entry["Fertilizer"]
        fert_note = fert_map.get(soil_key) or fert_map.get("default")
        water_note = f"{entry['Water Management']} ({irrig_key}: {irrig_tip})"
        pest_note = entry["Pest Control"]
        diseases = entry.get("Diseases & Remedies", {})
        disease_summary = "; ".join(f"{k}: {v}" for k, v in diseases.items())
        seeds_note = entry.get("Seeds", f"Select certified {season or 'seasonal'} high-yield seeds.")
        general = entry.get("General Advice", "Follow recommended spacing and weed-free early growth.")
    else:
        crop_label = str(crop or "selected crop").strip() or "selected crop"
        fert_note = f"For {crop_label} in {soil_key} soil: get a soil health card test and split Nitrogen with basal P/K and compost."
        water_note = f"Match {irrig_key} schedule to flowering/fruiting peaks. {irrig_tip}"
        pest_note = f"Deploy yellow sticky & pheromone traps early for {crop_label}; prefer neem/Bt bio-sprays first."
        disease_summary = "Leaf Spot / Blight: Ensure spacing, clear lower infected leaves, and avoid overhead irrigation late in the day."
        seeds_note = f"Choose certified, region-adapted {crop_label} varieties resistant to major {season or 'seasonal'} diseases."
        general = f"Follow clean field sanitation and crop rotation with legumes after harvesting {crop_label}."

    if area_acres:
        fert_note = f"{fert_note} | {_estimate_fertilizer_bags(crop_key, area_acres)}"

    return {
        "Fertilizer": fert_note,
        "Soil Health": soil_tip,
        "Water Management": water_note,
        "Pest Control": pest_note,
        "Diseases & Remedies": disease_summary,
        "Recommended Seeds": seeds_note,
        "General Advice": general,
    }


def get_crop_diseases(crop=None):
    crop_key = _match_key(CROP_KNOWLEDGE, crop)
    if crop_key:
        return CROP_KNOWLEDGE[crop_key].get("Diseases & Remedies", {})
    return {
        "Fungal Leaf Spot / Blight": "Remove heavily infected leaves, avoid waterlogging, and apply Trichoderma bio-shield or recommended copper spray.",
        "Root / Collar Rot": "Improve drainage immediately and drench root zone with Trichoderma viride culture.",
        "Sap-Sucking Viral Vectors": "Control aphids/whiteflies early with neem oil (3 ml/L) and remove symptomatic plants.",
    }
