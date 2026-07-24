"""
Sample data for the public repo — entirely fictional buildings and clients.
Swap in your own real data via my_data.py (git-ignored, never committed) to
use this tool with your actual business.
"""

BUILDINGS_RAW = [
    dict(name="Maple Crest Apartments", address="120 Fictional Ave, Sampleville, QC",
         promo="1 month free",
         standard="standard 2.5x rent, 550+ credit,",
         prices="studio: 1200$\n1bed: 1450$\n2bed: 1900$"),
    dict(name="Riverside Commons", address="45 Placeholder St, Sampleville, QC",
         promo="1 month free 1 year or 2 months free for 2 year lease",
         standard="high standard 3x rent, credit 600+",
         prices="studio: 1350$\n1bed: 1600$\n2bed: 2100$\n3bed: 2600$"),
    dict(name="The Hollowbrook", address="8 Example Blvd, Sampleville, QC",
         promo="check list",
         standard="high standard 3x rent, credit 600+",
         prices="1bed: 1750$\n2bed: 2200$"),
]

DEALS_RAW = [
    dict(client="Doctor Octopus", unit="212", building="Maple Crest Apartments", rent=1450,
         owner="Sample Agent", stage="Closed and Won", unit_type="1 bedroom",
         applied="2026-06-01", move_in="2026-07-01", closed="2026-06-15"),
    dict(client="Jean Valjean", unit="305", building="Riverside Commons", rent=2100,
         owner="Sample Agent", stage="lease sent/signing apt confirmed", unit_type="2 bedrooms",
         applied="2026-06-10", move_in="2026-08-01", closed=None),
    dict(client="Wile E. Coyote", unit="9", building="The Hollowbrook", rent=1750,
         owner="Sample Agent", stage="refused by tenant", unit_type="1 bedroom",
         applied="2026-06-05", move_in="2026-07-15", closed=None),
]
