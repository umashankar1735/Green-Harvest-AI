# utils/db_utils.py

import os
import sqlite3
from datetime import datetime

DB_FILE = "data/agri_logs.db"


def _ensure_db():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop TEXT,
            location TEXT,
            soil_type TEXT,
            season TEXT,
            irrigation TEXT,
            weather TEXT,
            expert TEXT,
            market TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    return conn


def init_db():
    conn = _ensure_db()
    conn.close()


def log_interaction(farmer, weather, expert, market):
    conn = _ensure_db()
    try:
        cursor = conn.cursor()
        crop = farmer.get("Crop", "")
        location = farmer.get("Location", "")
        soil_type = farmer.get("SoilType") or farmer.get("Soiltype") or ""
        season = farmer.get("Season", "")
        irrigation = farmer.get("Irrigation") or farmer.get("irrigation") or ""
        cursor.execute(
            """
            INSERT INTO interactions
            (crop, location, soil_type, season, irrigation, weather, expert, market, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(crop),
                str(location),
                str(soil_type),
                str(season),
                str(irrigation),
                str(weather),
                str(expert),
                str(market),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def get_recent_interactions(limit=5):
    conn = _ensure_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT crop, location, soil_type, season, irrigation, timestamp
            FROM interactions
            ORDER BY id DESC
            LIMIT ?
            """,
            (int(limit),),
        )
        rows = cursor.fetchall()
        return [
            {
                "Crop": r[0],
                "Location": r[1],
                "Soil": r[2],
                "Season": r[3],
                "Irrigation": r[4],
                "Logged At": r[5],
            }
            for r in rows
        ]
    finally:
        conn.close()
