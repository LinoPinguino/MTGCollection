import psycopg2
import sys

# Connect to database (same credentials as database.py)
conn = psycopg2.connect(
    host="localhost",
    database="Scryfall",
    user="postgres",
    password="1234",
    port=5432
)
conn.autocommit = False
cur = conn.cursor()

passed = 0
failed = 0

def run_query(label, sql, expect_rows=None, expect_min_rows=None, is_modify=False):
    """Run a query, print results, and check expectations."""
    global passed, failed
    try:
        cur.execute(sql)
        if is_modify:
            rowcount = cur.rowcount
            print(f"  [PASS] {label} — {rowcount} row(s) affected")
            passed += 1
        else:
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description]
            count = len(rows)

            ok = True
            if expect_rows is not None and count != expect_rows:
                ok = False
            if expect_min_rows is not None and count < expect_min_rows:
                ok = False

            status = "PASS" if ok else "FAIL"
            if ok:
                passed += 1
            else:
                failed += 1

            print(f"  [{status}] {label} — {count} row(s) returned")
            # Print column headers and first few rows
            print(f"         Columns: {cols}")
            for row in rows[:5]:
                print(f"         {row}")
            if count > 5:
                print(f"         ... and {count - 5} more rows")
    except Exception as e:
        failed += 1
        print(f"  [FAIL] {label} — ERROR: {e}")
        conn.rollback()


# ============================================================
# CLEANUP: Remove test data from previous runs
# ============================================================
print("\n=== CLEANUP ===")
try:
    cur.execute("DELETE FROM deck_contains WHERE deck_id IN (SELECT deck_id FROM deck WHERE user_id IN (SELECT user_id FROM app_user WHERE username IN ('leonardo_fan','deck_master','aang_player')))")
    cur.execute("DELETE FROM owns WHERE user_id IN (SELECT user_id FROM app_user WHERE username IN ('leonardo_fan','deck_master','aang_player'))")
    cur.execute("DELETE FROM deck WHERE user_id IN (SELECT user_id FROM app_user WHERE username IN ('leonardo_fan','deck_master','aang_player'))")
    cur.execute("DELETE FROM app_user WHERE username IN ('leonardo_fan','deck_master','aang_player')")
    conn.commit()
    print("  Cleaned up previous test data.\n")
except Exception as e:
    conn.rollback()
    print(f"  Cleanup note: {e}\n")

# ============================================================
# 1. CARD SEARCH & FILTERING
# ============================================================
print("=== 1. CARD SEARCH & FILTERING ===")

run_query("Q1: Search cards by name (Turtle)",
    "SELECT oracle_id, name, type_line, mana_cost, mana_value FROM card WHERE name ILIKE '%Turtle%'",
    expect_min_rows=0)

run_query("Q2: Filter cards by mana value <= 2",
    "SELECT name, type_line, mana_cost, mana_value FROM card WHERE mana_value <= 2 ORDER BY mana_value ASC, name ASC",
    expect_min_rows=1)

run_query("Q3: Filter cards by type (Creature)",
    "SELECT name, type_line, mana_cost, mana_value FROM card WHERE type_line ILIKE '%Creature%' ORDER BY name",
    expect_min_rows=1)

run_query("Q4: Filter by creature subtype (Mutant)",
    "SELECT name, type_line, mana_cost, mana_value FROM card WHERE type_line ILIKE '%Mutant%' ORDER BY mana_value",
    expect_min_rows=0)

run_query("Q5: Card with printing details (Sokka)",
    """SELECT c.name, c.mana_cost, p.rarity, s.set_name, p.artist, p.image_url
       FROM card c
       JOIN printing p ON c.oracle_id = p.oracle_id
       JOIN mtg_set s ON p.set_code = s.set_code
       WHERE c.name ILIKE '%Sokka%'""",
    expect_min_rows=0)

run_query("Q6: All cards from set 'tmt'",
    """SELECT c.name, c.type_line, p.rarity, p.collector_number
       FROM card c JOIN printing p ON c.oracle_id = p.oracle_id
       WHERE p.set_code = 'tmt' ORDER BY p.collector_number""",
    expect_min_rows=1)

run_query("Q7: Card count by rarity per set",
    """SELECT s.set_name, p.rarity, COUNT(*) AS card_count
       FROM printing p JOIN mtg_set s ON p.set_code = s.set_code
       GROUP BY s.set_name, p.rarity ORDER BY s.set_name, p.rarity""",
    expect_min_rows=1)


# ============================================================
# 2. USER MANAGEMENT
# ============================================================
print("\n=== 2. USER MANAGEMENT ===")

run_query("Q8a: Register user 'leonardo_fan'",
    "INSERT INTO app_user (username, email, password_hash) VALUES ('leonardo_fan', 'leo@example.com', 'hashed_password_123')",
    is_modify=True)

run_query("Q8b: Register user 'deck_master'",
    "INSERT INTO app_user (username, email, password_hash) VALUES ('deck_master', 'deckmaster@example.com', 'hashed_password_456')",
    is_modify=True)

run_query("Q8c: Register user 'aang_player'",
    "INSERT INTO app_user (username, email, password_hash) VALUES ('aang_player', 'aang@example.com', 'hashed_password_789')",
    is_modify=True)

conn.commit()

run_query("Q9: Look up user by username",
    "SELECT user_id, username, email FROM app_user WHERE username = 'leonardo_fan'",
    expect_rows=1)

run_query("Q10: Update user email",
    "UPDATE app_user SET email = 'new_leo@example.com' WHERE username = 'leonardo_fan'",
    is_modify=True)

conn.commit()

run_query("Q11: List all registered users",
    "SELECT user_id, username, email FROM app_user ORDER BY user_id",
    expect_min_rows=3)


# ============================================================
# 3. COLLECTION TRACKING
# ============================================================
print("\n=== 3. COLLECTION TRACKING ===")

run_query("Q12a: Add card to collection (Improvised Arsenal x4)",
    """INSERT INTO owns (user_id, printing_id, qty)
       VALUES ((SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
               '003265d9-b2fc-4916-afc8-53ed2d6aa053', 4)""",
    is_modify=True)

run_query("Q12b: Add card to collection (Armaggon x2)",
    """INSERT INTO owns (user_id, printing_id, qty)
       VALUES ((SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
               '00436b30-d342-4c1d-81af-8f305bf53c86', 2)""",
    is_modify=True)

run_query("Q12c: Add card to collection (Sokka's Haiku x1)",
    """INSERT INTO owns (user_id, printing_id, qty)
       VALUES ((SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
               '004be4bc-ac3c-4026-8d36-f4687ab18c70', 1)""",
    is_modify=True)

conn.commit()

run_query("Q13: View user's full collection",
    """SELECT c.name, c.type_line, p.rarity, s.set_name, o.qty
       FROM owns o
       JOIN printing p ON o.printing_id = p.printing_id
       JOIN card c ON p.oracle_id = c.oracle_id
       JOIN mtg_set s ON p.set_code = s.set_code
       WHERE o.user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
       ORDER BY c.name""",
    expect_rows=3)

run_query("Q14: Update card quantity in collection",
    """UPDATE owns SET qty = 6
       WHERE user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
         AND printing_id = '003265d9-b2fc-4916-afc8-53ed2d6aa053'""",
    is_modify=True)

conn.commit()

run_query("Q15: Count total cards in collection",
    """SELECT u.username, SUM(o.qty) AS total_cards, COUNT(*) AS unique_printings
       FROM owns o JOIN app_user u ON o.user_id = u.user_id
       WHERE u.username = 'leonardo_fan' GROUP BY u.username""",
    expect_rows=1)

run_query("Q16: Remove a card from collection",
    """DELETE FROM owns
       WHERE user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
         AND printing_id = '004be4bc-ac3c-4026-8d36-f4687ab18c70'""",
    is_modify=True)

conn.commit()


# ============================================================
# 4. DECK CREATION & MANAGEMENT
# ============================================================
print("\n=== 4. DECK CREATION & MANAGEMENT ===")

run_query("Q17a: Create deck 'Turtle Power'",
    """INSERT INTO deck (user_id, deck_name, deck_format)
       VALUES ((SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
               'Turtle Power', 'Standard')""",
    is_modify=True)

run_query("Q17b: Create deck 'Control Deck'",
    """INSERT INTO deck (user_id, deck_name, deck_format)
       VALUES ((SELECT user_id FROM app_user WHERE username = 'deck_master'),
               'Control Deck', 'Commander')""",
    is_modify=True)

conn.commit()

run_query("Q18a: Add card to deck (Improvised Arsenal x4)",
    """INSERT INTO deck_contains (deck_id, printing_id, qty)
       VALUES ((SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power'),
               '003265d9-b2fc-4916-afc8-53ed2d6aa053', 4)""",
    is_modify=True)

run_query("Q18b: Add card to deck (Armaggon x2)",
    """INSERT INTO deck_contains (deck_id, printing_id, qty)
       VALUES ((SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power'),
               '00436b30-d342-4c1d-81af-8f305bf53c86', 2)""",
    is_modify=True)

conn.commit()

run_query("Q19: View deck contents",
    """SELECT d.deck_name, c.name, c.mana_cost, p.rarity, dc.qty
       FROM deck_contains dc
       JOIN deck d ON dc.deck_id = d.deck_id
       JOIN printing p ON dc.printing_id = p.printing_id
       JOIN card c ON p.oracle_id = c.oracle_id
       WHERE d.deck_name = 'Turtle Power'
       ORDER BY c.mana_value, c.name""",
    expect_rows=2)

run_query("Q20: List all decks for a user",
    """SELECT d.deck_id, d.deck_name, d.deck_format, d.created_at
       FROM deck d JOIN app_user u ON d.user_id = u.user_id
       WHERE u.username = 'leonardo_fan' ORDER BY d.created_at DESC""",
    expect_rows=1)

run_query("Q21: Total card count in deck",
    """SELECT d.deck_name, d.deck_format, SUM(dc.qty) AS total_cards
       FROM deck d JOIN deck_contains dc ON d.deck_id = dc.deck_id
       WHERE d.deck_name = 'Turtle Power'
       GROUP BY d.deck_name, d.deck_format""",
    expect_rows=1)

run_query("Q22: Update card quantity in deck",
    """UPDATE deck_contains SET qty = 3
       WHERE deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power')
         AND printing_id = '003265d9-b2fc-4916-afc8-53ed2d6aa053'""",
    is_modify=True)

conn.commit()

run_query("Q23: Remove a card from deck",
    """DELETE FROM deck_contains
       WHERE deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power')
         AND printing_id = '00436b30-d342-4c1d-81af-8f305bf53c86'""",
    is_modify=True)

conn.commit()

run_query("Q24: Rename a deck",
    "UPDATE deck SET deck_name = 'Turtle Power v2' WHERE deck_name = 'Turtle Power'",
    is_modify=True)

conn.commit()

run_query("Q25: Delete a deck (cascades to deck_contains)",
    "DELETE FROM deck WHERE deck_name = 'Control Deck'",
    is_modify=True)

conn.commit()


# ============================================================
# 5. SHARING & BROWSING DECKS
# ============================================================
print("\n=== 5. SHARING & BROWSING DECKS ===")

run_query("Q26: Browse all decks from all users",
    """SELECT u.username, d.deck_name, d.deck_format, d.created_at
       FROM deck d JOIN app_user u ON d.user_id = u.user_id
       ORDER BY d.created_at DESC""",
    expect_min_rows=1)

run_query("Q27: View another user's deck contents",
    """SELECT u.username, d.deck_name, c.name, c.mana_cost, c.type_line, dc.qty
       FROM deck_contains dc
       JOIN deck d ON dc.deck_id = d.deck_id
       JOIN app_user u ON d.user_id = u.user_id
       JOIN printing p ON dc.printing_id = p.printing_id
       JOIN card c ON p.oracle_id = c.oracle_id
       WHERE u.username = 'leonardo_fan' AND d.deck_name = 'Turtle Power v2'
       ORDER BY c.mana_value""",
    expect_min_rows=0)

run_query("Q28: Find which users own a specific card",
    """SELECT u.username, o.qty
       FROM owns o
       JOIN app_user u ON o.user_id = u.user_id
       JOIN printing p ON o.printing_id = p.printing_id
       JOIN card c ON p.oracle_id = c.oracle_id
       WHERE c.name = 'Improvised Arsenal'""",
    expect_min_rows=1)


# ============================================================
# 6. ADVANCED QUERIES / ANALYTICS
# ============================================================
print("\n=== 6. ADVANCED QUERIES / ANALYTICS ===")

run_query("Q29: Mana curve of a deck",
    """SELECT c.mana_value, SUM(dc.qty) AS card_count
       FROM deck_contains dc
       JOIN printing p ON dc.printing_id = p.printing_id
       JOIN card c ON p.oracle_id = c.oracle_id
       WHERE dc.deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power v2')
       GROUP BY c.mana_value ORDER BY c.mana_value""",
    expect_min_rows=0)

run_query("Q30: Cards in collection NOT in any deck",
    """SELECT c.name, s.set_name, o.qty
       FROM owns o
       JOIN printing p ON o.printing_id = p.printing_id
       JOIN card c ON p.oracle_id = c.oracle_id
       JOIN mtg_set s ON p.set_code = s.set_code
       WHERE o.user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
         AND o.printing_id NOT IN (
             SELECT dc.printing_id FROM deck_contains dc
             JOIN deck d ON dc.deck_id = d.deck_id
             WHERE d.user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'))""",
    expect_min_rows=0)

run_query("Q31: Delete a user (cascades to owns, deck, deck_contains)",
    "DELETE FROM app_user WHERE username = 'aang_player'",
    is_modify=True)

conn.commit()


# ============================================================
# FINAL CLEANUP & SUMMARY
# ============================================================
print("\n=== CLEANUP: Removing test data ===")
try:
    cur.execute("DELETE FROM deck_contains WHERE deck_id IN (SELECT deck_id FROM deck WHERE user_id IN (SELECT user_id FROM app_user WHERE username IN ('leonardo_fan','deck_master')))")
    cur.execute("DELETE FROM owns WHERE user_id IN (SELECT user_id FROM app_user WHERE username IN ('leonardo_fan','deck_master'))")
    cur.execute("DELETE FROM deck WHERE user_id IN (SELECT user_id FROM app_user WHERE username IN ('leonardo_fan','deck_master'))")
    cur.execute("DELETE FROM app_user WHERE username IN ('leonardo_fan','deck_master')")
    conn.commit()
    print("  Test data cleaned up successfully.")
except Exception as e:
    conn.rollback()
    print(f"  Cleanup error: {e}")

cur.close()
conn.close()

# Summary
print(f"\n{'='*50}")
print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed} queries")
print(f"{'='*50}")

sys.exit(1 if failed > 0 else 0)
