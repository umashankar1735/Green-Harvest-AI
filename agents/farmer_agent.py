import csv


def get_farmer_context():
    try:
        with open("data/farmer_advisor_dataset.csv", newline="", encoding="utf-8") as f:
            row = next(csv.DictReader(f), None)
            if row:
                return row
    except Exception:
        pass
    return {
        "Name": "Ramesh",
        "Location": "Tamil Nadu",
        "Crop": "Rice",
        "SoilType": "Clay",
        "Season": "Kharif",
        "Irrigation": "Canal",
    }
