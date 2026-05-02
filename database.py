import os
import csv

import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    conn = psycopg.connect(DATABASE_URL)
else:
    conn = psycopg.connect(
        host=os.environ.get("PGHOST", "localhost"),
        dbname=os.environ.get("PGDATABASE", "Scryfall"),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ.get("PGPASSWORD", "postgres"),
        port=int(os.environ.get("PGPORT", "5432")),
        sslmode=os.environ.get("PGSSLMODE", "prefer"),
    )

cur = conn.cursor()

# Create tables
with open("412DDL.ddl", "r") as file:
    ddl = file.read()

cur.execute(ddl)


# Insert data into tables from mtg_set.csv
with open("mtg_set.csv", newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for line in reader:
        cur.execute("""
            INSERT INTO mtg_set (set_code, set_name, release_date)
            VALUES (%s, %s, %s)
        """, (
            line["set_code"],
            line["set_name"],
            line["release_date"]
        ))

# Insert data into tables from card.csv
with open("card.csv", newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for line in reader:
        cur.execute("""
            INSERT INTO card (oracle_id, name, type_line, mana_cost, oracle_text, mana_value)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            line["oracle_id"],
            line["name"],
            line["type_line"],
            line["mana_cost"],
            line["oracle_text"],
            line["mana_value"]
        ))

# Insert data into tables from printing.csv
with open("printing.csv", newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for line in reader:
        cur.execute("""
            INSERT INTO printing (printing_id, oracle_id, set_code, collector_number, rarity, artist, image_url)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            line["printing_id"],
            line["oracle_id"],
            line["set_code"],
            line["collector_number"],
            line["rarity"],
            line["artist"],
            line["image_url"]
        ))


conn.commit()
cur.close()
conn.close()