from datetime import date, datetime
from decimal import Decimal

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import generate_password_hash


app = Flask(__name__)
CORS(app)


DB_CONFIG = {
    "host": "localhost",
    "database": "Scryfall",
    "user": "postgres",
    "password": "postgres", #Switch password to 1234 if you want to match other docs.
    "port": 5432,
}


def clean_for_json(value):
    if isinstance(value, list):
        return [clean_for_json(item) for item in value]

    if isinstance(value, dict):
        return {key: clean_for_json(val) for key, val in value.items()}

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    return value


def json_response(data, status=200):
    return jsonify(clean_for_json(data)), status


def run_query(sql, params=None, fetch="all", commit=False):
    params = params or []

    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)

            result = None

            if fetch == "one":
                result = cur.fetchone()
            elif fetch == "all":
                result = cur.fetchall()

            if commit:
                conn.commit()

            return result

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


@app.errorhandler(Exception)
def handle_error(error):
    return json_response({"error": str(error)}, 400)


@app.get("/api/health")
def health():
    return json_response({"status": "ok"})


# ------------------------------------------------------------
# USERS
# ------------------------------------------------------------

@app.get("/api/users")
def get_users():
    users = run_query("""
        SELECT user_id, username, email
        FROM app_user
        ORDER BY user_id;
    """)

    return json_response({"users": users})


@app.post("/api/users")
def create_user():
    data = request.get_json() or {}

    username = data.get("username")
    email = data.get("email")
    password = data.get("password") or data.get("password_hash") or "demo_password"

    if not username or not email:
        return json_response({"error": "username and email are required"}, 400)

    password_hash = generate_password_hash(password)

    user = run_query("""
        INSERT INTO app_user (username, email, password_hash)
        VALUES (%s, %s, %s)
        RETURNING user_id, username, email;
    """, [username, email, password_hash], fetch="one", commit=True)

    return json_response(user, 201)


# ------------------------------------------------------------
# CARD SEARCH
# ------------------------------------------------------------

@app.get("/api/cards")
def get_cards():
    name = request.args.get("name")
    set_code = request.args.get("set_code")
    card_type = request.args.get("type")
    max_mana_value = request.args.get("max_mana_value")
    rarity = request.args.get("rarity")

    where_clauses = []
    params = []

    if name:
        where_clauses.append("c.name ILIKE %s")
        params.append(f"%{name}%")

    if set_code:
        where_clauses.append("p.set_code ILIKE %s")
        params.append(set_code)

    if card_type:
        where_clauses.append("c.type_line ILIKE %s")
        params.append(f"%{card_type}%")

    if max_mana_value:
        where_clauses.append("c.mana_value <= %s")
        params.append(max_mana_value)

    if rarity:
        where_clauses.append("p.rarity ILIKE %s")
        params.append(rarity)

    where_sql = ""
    if where_clauses:
        where_sql = "WHERE " + " AND ".join(where_clauses)

    cards = run_query(f"""
        SELECT
            p.printing_id,
            c.oracle_id,
            c.name,
            c.type_line,
            c.mana_cost,
            c.oracle_text,
            c.mana_value,
            p.set_code,
            s.set_name,
            p.collector_number,
            p.rarity,
            p.artist,
            p.image_url
        FROM printing p
        JOIN card c ON p.oracle_id = c.oracle_id
        JOIN mtg_set s ON p.set_code = s.set_code
        {where_sql}
        ORDER BY c.name, p.set_code, p.collector_number
        LIMIT 250;
    """, params)

    return json_response({"cards": cards})


# ------------------------------------------------------------
# COLLECTION
# ------------------------------------------------------------

@app.get("/api/collection")
def get_collection():
    user_id = request.args.get("user_id")

    if not user_id:
        return json_response({"error": "user_id is required"}, 400)

    collection = run_query("""
        SELECT
            p.printing_id,
            c.oracle_id,
            c.name,
            c.type_line,
            c.mana_cost,
            c.oracle_text,
            c.mana_value,
            p.set_code,
            s.set_name,
            p.collector_number,
            p.rarity,
            p.artist,
            p.image_url,
            o.qty
        FROM owns o
        JOIN printing p ON o.printing_id = p.printing_id
        JOIN card c ON p.oracle_id = c.oracle_id
        JOIN mtg_set s ON p.set_code = s.set_code
        WHERE o.user_id = %s
        ORDER BY c.name;
    """, [user_id])

    return json_response({"collection": collection})


@app.post("/api/collection")
def add_to_collection():
    data = request.get_json() or {}

    user_id = data.get("user_id")
    printing_id = data.get("printing_id")
    qty = int(data.get("qty", 1))

    if not user_id or not printing_id:
        return json_response({"error": "user_id and printing_id are required"}, 400)

    existing = run_query("""
        SELECT qty
        FROM owns
        WHERE user_id = %s AND printing_id = %s;
    """, [user_id, printing_id], fetch="one")

    if existing:
        run_query("""
            UPDATE owns
            SET qty = qty + %s
            WHERE user_id = %s AND printing_id = %s;
        """, [qty, user_id, printing_id], fetch=None, commit=True)
    else:
        run_query("""
            INSERT INTO owns (user_id, printing_id, qty)
            VALUES (%s, %s, %s);
        """, [user_id, printing_id, qty], fetch=None, commit=True)

    return json_response({"message": "Card added to collection"})


@app.put("/api/collection/<printing_id>")
def update_collection_item(printing_id):
    data = request.get_json() or {}

    user_id = data.get("user_id")
    qty = data.get("qty")

    if not user_id or qty is None:
        return json_response({"error": "user_id and qty are required"}, 400)

    run_query("""
        UPDATE owns
        SET qty = %s
        WHERE user_id = %s AND printing_id = %s;
    """, [qty, user_id, printing_id], fetch=None, commit=True)

    return json_response({"message": "Collection quantity updated"})


@app.delete("/api/collection/<printing_id>")
def delete_collection_item(printing_id):
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id") or request.args.get("user_id")

    if not user_id:
        return json_response({"error": "user_id is required"}, 400)

    run_query("""
        DELETE FROM owns
        WHERE user_id = %s AND printing_id = %s;
    """, [user_id, printing_id], fetch=None, commit=True)

    return json_response({"message": "Card removed from collection"})


# ------------------------------------------------------------
# DECKS
# ------------------------------------------------------------

@app.get("/api/decks")
def get_decks():
    user_id = request.args.get("user_id")

    if not user_id:
        return json_response({"error": "user_id is required"}, 400)

    decks = run_query("""
        SELECT
            d.deck_id,
            d.deck_name,
            d.deck_format,
            d.created_at,
            COALESCE(SUM(dc.qty), 0) AS total_cards
        FROM deck d
        LEFT JOIN deck_contains dc ON d.deck_id = dc.deck_id
        WHERE d.user_id = %s
        GROUP BY d.deck_id, d.deck_name, d.deck_format, d.created_at
        ORDER BY d.created_at DESC;
    """, [user_id])

    return json_response({"decks": decks})


@app.post("/api/decks")
def create_deck():
    data = request.get_json() or {}

    user_id = data.get("user_id")
    deck_name = data.get("deck_name")
    deck_format = data.get("deck_format") or "Casual"

    if not user_id or not deck_name:
        return json_response({"error": "user_id and deck_name are required"}, 400)

    deck = run_query("""
        INSERT INTO deck (user_id, deck_name, deck_format)
        VALUES (%s, %s, %s)
        RETURNING deck_id, user_id, deck_name, deck_format, created_at;
    """, [user_id, deck_name, deck_format], fetch="one", commit=True)

    return json_response(deck, 201)


def get_deck_detail(deck_id):
    deck = run_query("""
        SELECT
            d.deck_id,
            d.deck_name,
            d.deck_format,
            d.created_at,
            u.username
        FROM deck d
        JOIN app_user u ON d.user_id = u.user_id
        WHERE d.deck_id = %s;
    """, [deck_id], fetch="one")

    if not deck:
        return None

    cards = run_query("""
        SELECT
            p.printing_id,
            c.oracle_id,
            c.name,
            c.type_line,
            c.mana_cost,
            c.oracle_text,
            c.mana_value,
            p.set_code,
            s.set_name,
            p.collector_number,
            p.rarity,
            p.artist,
            p.image_url,
            dc.qty
        FROM deck_contains dc
        JOIN printing p ON dc.printing_id = p.printing_id
        JOIN card c ON p.oracle_id = c.oracle_id
        JOIN mtg_set s ON p.set_code = s.set_code
        WHERE dc.deck_id = %s
        ORDER BY c.mana_value, c.name;
    """, [deck_id])

    deck["cards"] = cards
    deck["total_cards"] = sum(card["qty"] for card in cards)

    return deck


@app.get("/api/decks/<int:deck_id>")
def get_deck(deck_id):
    deck = get_deck_detail(deck_id)

    if not deck:
        return json_response({"error": "Deck not found"}, 404)

    return json_response(deck)


@app.put("/api/decks/<int:deck_id>")
def update_deck(deck_id):
    data = request.get_json() or {}

    deck_name = data.get("deck_name")
    deck_format = data.get("deck_format")

    if not deck_name and not deck_format:
        return json_response({"error": "deck_name or deck_format is required"}, 400)

    if deck_name and deck_format:
        run_query("""
            UPDATE deck
            SET deck_name = %s, deck_format = %s
            WHERE deck_id = %s;
        """, [deck_name, deck_format, deck_id], fetch=None, commit=True)
    elif deck_name:
        run_query("""
            UPDATE deck
            SET deck_name = %s
            WHERE deck_id = %s;
        """, [deck_name, deck_id], fetch=None, commit=True)
    else:
        run_query("""
            UPDATE deck
            SET deck_format = %s
            WHERE deck_id = %s;
        """, [deck_format, deck_id], fetch=None, commit=True)

    return json_response({"message": "Deck updated"})


@app.delete("/api/decks/<int:deck_id>")
def delete_deck(deck_id):
    run_query("""
        DELETE FROM deck
        WHERE deck_id = %s;
    """, [deck_id], fetch=None, commit=True)

    return json_response({"message": "Deck deleted"})


# ------------------------------------------------------------
# DECK CARDS
# ------------------------------------------------------------

@app.post("/api/decks/<int:deck_id>/cards")
def add_card_to_deck(deck_id):
    data = request.get_json() or {}

    printing_id = data.get("printing_id")
    qty = int(data.get("qty", 1))

    if not printing_id:
        return json_response({"error": "printing_id is required"}, 400)

    existing = run_query("""
        SELECT qty
        FROM deck_contains
        WHERE deck_id = %s AND printing_id = %s;
    """, [deck_id, printing_id], fetch="one")

    if existing:
        run_query("""
            UPDATE deck_contains
            SET qty = qty + %s
            WHERE deck_id = %s AND printing_id = %s;
        """, [qty, deck_id, printing_id], fetch=None, commit=True)
    else:
        run_query("""
            INSERT INTO deck_contains (deck_id, printing_id, qty)
            VALUES (%s, %s, %s);
        """, [deck_id, printing_id, qty], fetch=None, commit=True)

    return json_response({"message": "Card added to deck"})


@app.put("/api/decks/<int:deck_id>/cards/<printing_id>")
def update_deck_card(deck_id, printing_id):
    data = request.get_json() or {}

    qty = data.get("qty")

    if qty is None:
        return json_response({"error": "qty is required"}, 400)

    run_query("""
        UPDATE deck_contains
        SET qty = %s
        WHERE deck_id = %s AND printing_id = %s;
    """, [qty, deck_id, printing_id], fetch=None, commit=True)

    return json_response({"message": "Deck card quantity updated"})


@app.delete("/api/decks/<int:deck_id>/cards/<printing_id>")
def delete_deck_card(deck_id, printing_id):
    run_query("""
        DELETE FROM deck_contains
        WHERE deck_id = %s AND printing_id = %s;
    """, [deck_id, printing_id], fetch=None, commit=True)

    return json_response({"message": "Card removed from deck"})


# ------------------------------------------------------------
# PUBLIC DECK BROWSING
# ------------------------------------------------------------

@app.get("/api/public-decks")
def get_public_decks():
    decks = run_query("""
        SELECT
            d.deck_id,
            d.deck_name,
            d.deck_format,
            d.created_at,
            u.username,
            COALESCE(SUM(dc.qty), 0) AS total_cards
        FROM deck d
        JOIN app_user u ON d.user_id = u.user_id
        LEFT JOIN deck_contains dc ON d.deck_id = dc.deck_id
        GROUP BY d.deck_id, d.deck_name, d.deck_format, d.created_at, u.username
        ORDER BY d.created_at DESC;
    """)

    return json_response({"decks": decks})


@app.get("/api/public-decks/<int:deck_id>")
def get_public_deck(deck_id):
    deck = get_deck_detail(deck_id)

    if not deck:
        return json_response({"error": "Deck not found"}, 404)

    return json_response(deck)


if __name__ == "__main__":
    app.run(debug=True, port=5000)