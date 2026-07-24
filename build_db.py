"""
Builds unitup.db from either your real data (my_data.py, git-ignored, never
committed) or the bundled fictional sample data (sample_data.py), so this
tool is safe to run and share publicly without exposing real client names,
addresses, or business data.

Run this once to create/refresh the database, then use ask.py to query it.
"""

import re
import sqlite3
from pathlib import Path

try:
    from my_data import BUILDINGS_RAW, DEALS_RAW
    print("Using your real data (my_data.py).")
except ImportError:
    from sample_data import BUILDINGS_RAW, DEALS_RAW
    print("No my_data.py found, using the fictional sample data instead.")

DB_PATH = Path(__file__).parent / "unitup.db"


def parse_prices(price_text):
    """Turns messy strings like 'studio: 1350$\\n 1bed: 1550$' into a dict."""
    prices = {"studio": None, "1bed": None, "2bed": None, "3bed": None, "4bed": None}
    if not price_text:
        return prices
    for line in price_text.replace("\t", "\n").split("\n"):
        line = line.strip().lower()
        m = re.match(r"(studio|1\s*bed|2\s*bed|3\s*bed|4\s*bed)\s*:\s*([\d.]+)", line)
        if m:
            key = m.group(1).replace(" ", "")
            prices[key] = float(m.group(2))
    return prices


# Raw building data pulled from the Buildings board (18417930780)
def build():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE buildings (
            id INTEGER PRIMARY KEY,
            name TEXT,
            address TEXT,
            promotion TEXT,
            application_standard TEXT,
            studio_price REAL,
            price_1bed REAL,
            price_2bed REAL,
            price_3bed REAL,
            price_4bed REAL
        )
    """)
    for b in BUILDINGS_RAW:
        p = parse_prices(b["prices"])
        cur.execute(
            "INSERT INTO buildings (name, address, promotion, application_standard, "
            "studio_price, price_1bed, price_2bed, price_3bed, price_4bed) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (b["name"], b["address"], b["promo"], b["standard"],
             p["studio"], p["1bed"], p["2bed"], p["3bed"], p["4bed"])
        )

    cur.execute("""
        CREATE TABLE deals (
            id INTEGER PRIMARY KEY,
            client_name TEXT,
            unit_number TEXT,
            building_name TEXT,
            rent REAL,
            owner TEXT,
            deal_stage TEXT,
            unit_type TEXT,
            applied_date TEXT,
            move_in_date TEXT,
            closed_date TEXT
        )
    """)
    for d in DEALS_RAW:
        cur.execute(
            "INSERT INTO deals (client_name, unit_number, building_name, rent, owner, "
            "deal_stage, unit_type, applied_date, move_in_date, closed_date) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (d["client"], d["unit"], d["building"], d["rent"], d["owner"],
             d["stage"], d["unit_type"], d["applied"], d["move_in"], d["closed"])
        )

    conn.commit()
    conn.close()
    print(f"Built {DB_PATH} with {len(BUILDINGS_RAW)} buildings and {len(DEALS_RAW)} deals.")


if __name__ == "__main__":
    build()
