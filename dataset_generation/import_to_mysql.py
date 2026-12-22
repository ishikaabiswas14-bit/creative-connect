import os
from pathlib import Path
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

ca_path = ROOT_DIR / os.getenv("CA_CERT_PATH", "ca.pem")
DATA_DIR = Path(__file__).resolve().parent / "data"

BATCH_SIZE = 200

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "4000")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "creative_connect"),
        ssl_ca=str(ca_path),
        ssl_verify_cert=True,
        connection_timeout=30,
    )

try:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SET foreign_key_checks = 0")
    print("✅ Connected to TiDB Cloud!")
except mysql.connector.Error as err:
    print(f"❌ Error: {err}")
    raise

print("\n📥 Reading artists CSV...")
artists_df = pd.read_csv(DATA_DIR / "artists_enriched.csv")
print(f"   Found {len(artists_df)} artists")

artist_sql = """
INSERT IGNORE INTO artists
(artist_id, name, category, specialization, experience_years,
 price_min, price_max, city, state, city_tier, city_population,
 city_literacy, city_graduates, rating, total_bookings, is_active)
VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
"""

batch = []
for i, (_, row) in enumerate(artists_df.iterrows(), 1):
    spec = row.get("specialization", "General")
    if pd.isna(spec):
        spec = "General"
    rating = None if pd.isna(row["rating"]) else row["rating"]

    batch.append((
        row["artist_id"], row["name"], row["category"], spec,
        row["experience_years"], row["price_min"], row["price_max"],
        row["city"], row["state"], row["city_tier"], row["city_population"],
        row["city_literacy"], row["city_graduates"], rating,
        row["total_bookings"], bool(row["is_active"]),
    ))

    if len(batch) >= BATCH_SIZE:
        cursor.executemany(artist_sql, batch)
        conn.commit()
        print(f"   ✅ Inserted {i}/{len(artists_df)} artists...")
        batch.clear()

if batch:
    cursor.executemany(artist_sql, batch)
    conn.commit()
    print(f"   ✅ Inserted final batch ({len(artists_df)} total)")

print("\n📥 Reading venues CSV...")
venues_df = pd.read_csv(DATA_DIR / "venues_dataset.csv")
print(f"   Found {len(venues_df)} venues")

venue_sql = """
INSERT IGNORE INTO venues
(venue_id, name, type, city, capacity, budget_min, budget_max, preferred_genre, rating)
VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
"""

batch = []
for i, (_, row) in enumerate(venues_df.iterrows(), 1):
    batch.append((
        row["venue_id"], row["name"], row["type"], row["city"],
        row["capacity"], row["budget_min"], row["budget_max"],
        row["preferred_genre"], row["rating"],
    ))

    if len(batch) >= BATCH_SIZE:
        cursor.executemany(venue_sql, batch)
        conn.commit()
        print(f"   ✅ Inserted {i}/{len(venues_df)} venues...")
        batch.clear()

if batch:
    cursor.executemany(venue_sql, batch)
    conn.commit()
    print(f"   ✅ Inserted final batch ({len(venues_df)} total)")

cursor.close()
conn.close()
print("\n🎉 Database setup complete!")