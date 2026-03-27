import requests
import psycopg2
import csv

# Connect to database
conn = psycopg2.connect(
    host="localhost",
    database="Scryfall",
    user="postgres",
    password="1234",
    port=5432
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
            line.get("type_line"),
            line.get("mana_cost"),
            line.get("oracle_text"),
            float(line["mana_value"]) if line["mana_value"] else None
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
            line.get("collector_number"),
            line.get("rarity"),
            line.get("artist"),
            line.get("image_url")
        ))


conn.commit()
cur.close()
conn.close()