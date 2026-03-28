-- ============================================================
-- MTG Collection Tracker - Sample SQL Queries
-- Covers: SELECT, INSERT, UPDATE, DELETE operations
-- across all application features
-- ============================================================


-- ============================================================
-- 1. CARD SEARCH & FILTERING (Core feature of the application)
-- ============================================================

-- Q1: Search cards by name (partial match)
SELECT oracle_id, name, type_line, mana_cost, mana_value
FROM card
WHERE name ILIKE '%Turtle%';

-- Q2: Filter cards by mana value (find cheap creatures to play early)
SELECT name, type_line, mana_cost, mana_value
FROM card
WHERE mana_value <= 2
ORDER BY mana_value ASC, name ASC;

-- Q3: Filter cards by type (find all Creatures)
SELECT name, type_line, mana_cost, mana_value
FROM card
WHERE type_line ILIKE '%Creature%'
ORDER BY name;

-- Q4: Filter cards by creature subtype (find all Mutant creatures)
SELECT name, type_line, mana_cost, mana_value
FROM card
WHERE type_line ILIKE '%Mutant%'
ORDER BY mana_value;

-- Q5: Search cards with their printing details and set info
SELECT c.name, c.mana_cost, p.rarity, s.set_name, p.artist, p.image_url
FROM card c
JOIN printing p ON c.oracle_id = p.oracle_id
JOIN mtg_set s ON p.set_code = s.set_code
WHERE c.name ILIKE '%Sokka%';

-- Q6: List all cards from a specific set
SELECT c.name, c.type_line, p.rarity, p.collector_number
FROM card c
JOIN printing p ON c.oracle_id = p.oracle_id
WHERE p.set_code = 'tmt'
ORDER BY p.collector_number::int;

-- Q7: Count cards by rarity in each set
SELECT s.set_name, p.rarity, COUNT(*) AS card_count
FROM printing p
JOIN mtg_set s ON p.set_code = s.set_code
GROUP BY s.set_name, p.rarity
ORDER BY s.set_name, p.rarity;


-- ============================================================
-- 2. USER MANAGEMENT (Registration / Account)
-- ============================================================

-- Q8: Register new users (INSERT)
INSERT INTO app_user (username, email, password_hash)
VALUES ('leonardo_fan', 'leo@example.com', 'hashed_password_123');

INSERT INTO app_user (username, email, password_hash)
VALUES ('deck_master', 'deckmaster@example.com', 'hashed_password_456');

INSERT INTO app_user (username, email, password_hash)
VALUES ('aang_player', 'aang@example.com', 'hashed_password_789');

-- Q9: Look up a user by username
SELECT user_id, username, email
FROM app_user
WHERE username = 'leonardo_fan';

-- Q10: Update a user's email
UPDATE app_user
SET email = 'new_leo@example.com'
WHERE username = 'leonardo_fan';

-- Q11: List all registered users
SELECT user_id, username, email
FROM app_user
ORDER BY user_id;


-- ============================================================
-- 3. COLLECTION TRACKING (Users owning card printings)
-- ============================================================

-- Q12: Add cards to a user's collection (INSERT into owns)
-- User 'leonardo_fan' adds some cards they own
INSERT INTO owns (user_id, printing_id, qty)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    '003265d9-b2fc-4916-afc8-53ed2d6aa053',
    4
);

INSERT INTO owns (user_id, printing_id, qty)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    '00436b30-d342-4c1d-81af-8f305bf53c86',
    2
);

INSERT INTO owns (user_id, printing_id, qty)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    '004be4bc-ac3c-4026-8d36-f4687ab18c70',
    1
);

-- Q13: View a user's full collection with card details
SELECT c.name, c.type_line, p.rarity, s.set_name, o.qty
FROM owns o
JOIN printing p ON o.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
JOIN mtg_set s ON p.set_code = s.set_code
WHERE o.user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
ORDER BY c.name;

-- Q14: Update quantity of a card in collection (traded/bought more copies)
UPDATE owns
SET qty = 6
WHERE user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
  AND printing_id = '003265d9-b2fc-4916-afc8-53ed2d6aa053';

-- Q15: Count total cards in a user's collection
SELECT u.username, SUM(o.qty) AS total_cards, COUNT(*) AS unique_printings
FROM owns o
JOIN app_user u ON o.user_id = u.user_id
WHERE u.username = 'leonardo_fan'
GROUP BY u.username;

-- Q16: Remove a card from a user's collection
DELETE FROM owns
WHERE user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
  AND printing_id = '004be4bc-ac3c-4026-8d36-f4687ab18c70';


-- ============================================================
-- 4. DECK CREATION & MANAGEMENT
-- ============================================================

-- Q17: Create a new deck
INSERT INTO deck (user_id, deck_name, deck_format)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    'Turtle Power',
    'Standard'
);

INSERT INTO deck (user_id, deck_name, deck_format)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'deck_master'),
    'Control Deck',
    'Commander'
);

-- Q18: Add cards to a deck
INSERT INTO deck_contains (deck_id, printing_id, qty)
VALUES (
    (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power'),
    '003265d9-b2fc-4916-afc8-53ed2d6aa053',
    4
);

INSERT INTO deck_contains (deck_id, printing_id, qty)
VALUES (
    (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power'),
    '00436b30-d342-4c1d-81af-8f305bf53c86',
    2
);

-- Q19: View full deck contents with card details
SELECT d.deck_name, c.name, c.mana_cost, p.rarity, dc.qty
FROM deck_contains dc
JOIN deck d ON dc.deck_id = d.deck_id
JOIN printing p ON dc.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE d.deck_name = 'Turtle Power'
ORDER BY c.mana_value, c.name;

-- Q20: List all decks for a user
SELECT d.deck_id, d.deck_name, d.deck_format, d.created_at
FROM deck d
JOIN app_user u ON d.user_id = u.user_id
WHERE u.username = 'leonardo_fan'
ORDER BY d.created_at DESC;

-- Q21: Get total card count in a deck
SELECT d.deck_name, d.deck_format, SUM(dc.qty) AS total_cards
FROM deck d
JOIN deck_contains dc ON d.deck_id = dc.deck_id
WHERE d.deck_name = 'Turtle Power'
GROUP BY d.deck_name, d.deck_format;

-- Q22: Update quantity of a card in a deck
UPDATE deck_contains
SET qty = 3
WHERE deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power')
  AND printing_id = '003265d9-b2fc-4916-afc8-53ed2d6aa053';

-- Q23: Remove a card from a deck
DELETE FROM deck_contains
WHERE deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power')
  AND printing_id = '00436b30-d342-4c1d-81af-8f305bf53c86';

-- Q24: Rename a deck
UPDATE deck
SET deck_name = 'Turtle Power v2'
WHERE deck_name = 'Turtle Power';

-- Q25: Delete an entire deck (cascade removes deck_contains rows)
DELETE FROM deck
WHERE deck_name = 'Control Deck';


-- ============================================================
-- 5. SHARING & BROWSING DECKS (Social features)
-- ============================================================

-- Q26: Browse all public decks (list all decks from all users)
SELECT u.username, d.deck_name, d.deck_format, d.created_at
FROM deck d
JOIN app_user u ON d.user_id = u.user_id
ORDER BY d.created_at DESC;

-- Q27: View another user's deck contents (sharing/browsing)
SELECT u.username, d.deck_name, c.name, c.mana_cost, c.type_line, dc.qty
FROM deck_contains dc
JOIN deck d ON dc.deck_id = d.deck_id
JOIN app_user u ON d.user_id = u.user_id
JOIN printing p ON dc.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE u.username = 'leonardo_fan'
  AND d.deck_name = 'Turtle Power v2'
ORDER BY c.mana_value;

-- Q28: Find which users own a specific card
SELECT u.username, o.qty
FROM owns o
JOIN app_user u ON o.user_id = u.user_id
JOIN printing p ON o.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE c.name = 'Improvised Arsenal';


-- ============================================================
-- 6. ADVANCED QUERIES / ANALYTICS
-- ============================================================

-- Q29: Mana curve of a deck (distribution of mana values)
SELECT c.mana_value, SUM(dc.qty) AS card_count
FROM deck_contains dc
JOIN printing p ON dc.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE dc.deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power v2')
GROUP BY c.mana_value
ORDER BY c.mana_value;

-- Q30: Find cards in collection that are NOT in any deck
SELECT c.name, s.set_name, o.qty
FROM owns o
JOIN printing p ON o.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
JOIN mtg_set s ON p.set_code = s.set_code
WHERE o.user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
  AND o.printing_id NOT IN (
      SELECT dc.printing_id
      FROM deck_contains dc
      JOIN deck d ON dc.deck_id = d.deck_id
      WHERE d.user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
  );

-- Q31: Delete a user (cascades to owns, deck, deck_contains)
DELETE FROM app_user
WHERE username = 'aang_player';
