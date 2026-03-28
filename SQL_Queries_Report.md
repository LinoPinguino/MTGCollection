# SQL Queries Report - MTG Collection Tracker

## 1. Card Search & Filtering

These queries demonstrate the core card browsing and search functionality of the application.

### Q1: Search Cards by Name (Partial Match)
```sql
SELECT oracle_id, name, type_line, mana_cost, mana_value
FROM card
WHERE name ILIKE '%Turtle%';
```
**Result:** 10 rows returned

| name | type_line | mana_cost | mana_value |
|------|-----------|-----------|------------|
| Turtles in Time | Sorcery | {5}{U}{U} | 7.0 |
| Turtle Van | Artifact - Vehicle | {3} | 3.0 |
| Turtle Power! | Enchantment | {2}{G} | 3.0 |
| Turtles Forever | Instant | {3}{W} | 4.0 |
| Donatello, Turtle Techie | Legendary Creature - Mutant Ninja Turtle | {3}{U} | 4.0 |

### Q2: Filter Cards by Mana Value
```sql
SELECT name, type_line, mana_cost, mana_value
FROM card
WHERE mana_value <= 2
ORDER BY mana_value ASC, name ASC;
```
**Result:** 298 rows returned

| name | type_line | mana_cost | mana_value |
|------|-----------|-----------|------------|
| Abandoned Air Temple | Land | | 0.0 |
| Agna Qel'a | Land | | 0.0 |
| Ba Sing Se | Land | | 0.0 |
| Blood Crypt | Land - Swamp Mountain | | 0.0 |
| Featherbrained Filcher | Creature - Bird Mutant | {W} | 1.0 |

### Q3: Filter Cards by Type
```sql
SELECT name, type_line, mana_cost, mana_value
FROM card
WHERE type_line ILIKE '%Creature%'
ORDER BY name;
```
**Result:** 443 rows returned

| name | type_line | mana_cost | mana_value |
|------|-----------|-----------|------------|
| Aang, Swift Savior | Legendary Creature - Human Avatar Ally | | 3.0 |
| Aang, the Last Airbender | Legendary Creature - Human Avatar Ally | {3}{W} | 4.0 |
| Abigale, Eloquent First-Year | Legendary Creature - Bird Bard | {W/B}{W/B} | 2.0 |
| Action News Crew | Creature - Human Citizen | {1}{W} | 2.0 |
| Armaggon, Future Shark | Legendary Creature - Shark Horror Mutant | {6}{B}{B} | 8.0 |

### Q4: Filter by Creature Subtype
```sql
SELECT name, type_line, mana_cost, mana_value
FROM card
WHERE type_line ILIKE '%Mutant%'
ORDER BY mana_value;
```
**Result:** 61 rows returned

| name | type_line | mana_cost | mana_value |
|------|-----------|-----------|------------|
| Featherbrained Filcher | Creature - Bird Mutant | {W} | 1.0 |
| Leonardo, Leader in Blue | Legendary Creature - Mutant Ninja Turtle | {W} | 1.0 |
| Squirrelanoids | Creature - Squirrel Mutant | {B} | 1.0 |
| Dark Leo & Shredder | Legendary Creature - Mutant Ninja Turtle Human | {W}{B} | 2.0 |
| Super Shredder | Legendary Creature - Mutant Ninja Human | {1}{B} | 2.0 |

### Q5: Search Cards with Printing Details and Set Info
```sql
SELECT c.name, c.mana_cost, p.rarity, s.set_name, p.artist, p.image_url
FROM card c
JOIN printing p ON c.oracle_id = p.oracle_id
JOIN mtg_set s ON p.set_code = s.set_code
WHERE c.name ILIKE '%Sokka%';
```
**Result:** 6 rows returned

| name | mana_cost | rarity | set_name | artist |
|------|-----------|--------|----------|--------|
| Sokka's Haiku | {3}{U}{U} | uncommon | Avatar: The Last Airbender | Bun Toujo |
| Sokka, Bold Boomeranger | {U}{R} | rare | Avatar: The Last Airbender | Toni Infante |
| Sokka, Lateral Strategist | {1}{W/U}{W/U} | uncommon | Avatar: The Last Airbender | Axel Sauerwald |
| Sokka, Tenacious Tactician | {1}{U}{R}{W} | rare | Avatar: The Last Airbender | Faustine Dumontier |

### Q6: List All Cards from a Specific Set
```sql
SELECT c.name, c.type_line, p.rarity, p.collector_number
FROM card c
JOIN printing p ON c.oracle_id = p.oracle_id
WHERE p.set_code = 'tmt'
ORDER BY p.collector_number;
```
**Result:** 320 rows returned

| name | type_line | rarity | collector_number |
|------|-----------|--------|-----------------|
| Action News Crew | Creature - Human Citizen | common | 1 |
| Jennika, Bad Apple Big Sister | Legendary Creature - Mutant Ninja Turtle | common | 10 |
| Purple Dragon Punks | Creature - Human Rogue | common | 100 |
| Raphael, Most Attitude | Legendary Creature - Mutant Ninja Turtle | uncommon | 101 |
| Raphael, Ninja Destroyer | Legendary Creature - Mutant Ninja Turtle | mythic | 102 |

### Q7: Count Cards by Rarity in Each Set
```sql
SELECT s.set_name, p.rarity, COUNT(*) AS card_count
FROM printing p
JOIN mtg_set s ON p.set_code = s.set_code
GROUP BY s.set_name, p.rarity
ORDER BY s.set_name, p.rarity;
```
**Result:** 12 rows returned

| set_name | rarity | card_count |
|----------|--------|------------|
| Avatar: The Last Airbender | common | 106 |
| Avatar: The Last Airbender | mythic | 44 |
| Avatar: The Last Airbender | rare | 130 |
| Avatar: The Last Airbender | uncommon | 114 |
| Lorwyn Eclipsed | common | 96 |
| Lorwyn Eclipsed | mythic | 44 |
| Lorwyn Eclipsed | rare | 103 |
| Lorwyn Eclipsed | uncommon | 86 |
| Teenage Mutant Ninja Turtles | common | 60 |
| Teenage Mutant Ninja Turtles | mythic | 62 |
| Teenage Mutant Ninja Turtles | rare | 120 |
| Teenage Mutant Ninja Turtles | uncommon | 78 |


## 2. User Management

These queries handle user registration and account management.

### Q8: Register New Users (INSERT)
```sql
INSERT INTO app_user (username, email, password_hash)
VALUES ('leonardo_fan', 'leo@example.com', 'hashed_password_123');

INSERT INTO app_user (username, email, password_hash)
VALUES ('deck_master', 'deckmaster@example.com', 'hashed_password_456');

INSERT INTO app_user (username, email, password_hash)
VALUES ('aang_player', 'aang@example.com', 'hashed_password_789');
```
**Result:** 1 row affected per INSERT (3 users created)

### Q9: Look Up a User by Username
```sql
SELECT user_id, username, email
FROM app_user
WHERE username = 'leonardo_fan';
```
**Result:** 1 row returned

| user_id | username | email |
|---------|----------|-------|
| 1 | leonardo_fan | leo@example.com |

### Q10: Update a User's Email (UPDATE)
```sql
UPDATE app_user
SET email = 'new_leo@example.com'
WHERE username = 'leonardo_fan';
```
**Result:** 1 row affected

### Q11: List All Registered Users
```sql
SELECT user_id, username, email
FROM app_user
ORDER BY user_id;
```
**Result:** 3 rows returned

| user_id | username | email |
|---------|----------|-------|
| 1 | leonardo_fan | new_leo@example.com |
| 2 | deck_master | deckmaster@example.com |
| 3 | aang_player | aang@example.com |


## 3. Collection Tracking

These queries manage a user's personal card collection.

### Q12: Add Cards to a User's Collection (INSERT)
```sql
INSERT INTO owns (user_id, printing_id, qty)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    '003265d9-b2fc-4916-afc8-53ed2d6aa053', 4
);

INSERT INTO owns (user_id, printing_id, qty)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    '00436b30-d342-4c1d-81af-8f305bf53c86', 2
);

INSERT INTO owns (user_id, printing_id, qty)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    '004be4bc-ac3c-4026-8d36-f4687ab18c70', 1
);
```
**Result:** 1 row affected per INSERT (3 cards added to collection)

### Q13: View a User's Full Collection with Card Details
```sql
SELECT c.name, c.type_line, p.rarity, s.set_name, o.qty
FROM owns o
JOIN printing p ON o.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
JOIN mtg_set s ON p.set_code = s.set_code
WHERE o.user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
ORDER BY c.name;
```
**Result:** 3 rows returned

| name | type_line | rarity | set_name | qty |
|------|-----------|--------|----------|-----|
| Armaggon, Future Shark | Legendary Creature - Shark Horror Mutant | rare | Teenage Mutant Ninja Turtles | 2 |
| Improvised Arsenal | Artifact - Equipment | rare | Teenage Mutant Ninja Turtles | 4 |
| Sokka's Haiku | Instant - Lesson | uncommon | Avatar: The Last Airbender | 1 |

### Q14: Update Quantity of a Card in Collection (UPDATE)
```sql
UPDATE owns
SET qty = 6
WHERE user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
  AND printing_id = '003265d9-b2fc-4916-afc8-53ed2d6aa053';
```
**Result:** 1 row affected

### Q15: Count Total Cards in a User's Collection
```sql
SELECT u.username, SUM(o.qty) AS total_cards, COUNT(*) AS unique_printings
FROM owns o
JOIN app_user u ON o.user_id = u.user_id
WHERE u.username = 'leonardo_fan'
GROUP BY u.username;
```
**Result:** 1 row returned

| username | total_cards | unique_printings |
|----------|-------------|-----------------|
| leonardo_fan | 9 | 3 |

### Q16: Remove a Card from a User's Collection (DELETE)
```sql
DELETE FROM owns
WHERE user_id = (SELECT user_id FROM app_user WHERE username = 'leonardo_fan')
  AND printing_id = '004be4bc-ac3c-4026-8d36-f4687ab18c70';
```
**Result:** 1 row affected


## 4. Deck Creation & Management

These queries handle creating decks and managing their card contents.

### Q17: Create New Decks (INSERT)
```sql
INSERT INTO deck (user_id, deck_name, deck_format)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'leonardo_fan'),
    'Turtle Power', 'Standard'
);

INSERT INTO deck (user_id, deck_name, deck_format)
VALUES (
    (SELECT user_id FROM app_user WHERE username = 'deck_master'),
    'Control Deck', 'Commander'
);
```
**Result:** 1 row affected per INSERT (2 decks created)

### Q18: Add Cards to a Deck (INSERT)
```sql
INSERT INTO deck_contains (deck_id, printing_id, qty)
VALUES (
    (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power'),
    '003265d9-b2fc-4916-afc8-53ed2d6aa053', 4
);

INSERT INTO deck_contains (deck_id, printing_id, qty)
VALUES (
    (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power'),
    '00436b30-d342-4c1d-81af-8f305bf53c86', 2
);
```
**Result:** 1 row affected per INSERT (2 cards added to deck)

### Q19: View Full Deck Contents with Card Details
```sql
SELECT d.deck_name, c.name, c.mana_cost, p.rarity, dc.qty
FROM deck_contains dc
JOIN deck d ON dc.deck_id = d.deck_id
JOIN printing p ON dc.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE d.deck_name = 'Turtle Power'
ORDER BY c.mana_value, c.name;
```
**Result:** 2 rows returned

| deck_name | name | mana_cost | rarity | qty |
|-----------|------|-----------|--------|-----|
| Turtle Power | Improvised Arsenal | {1}{R} | rare | 4 |
| Turtle Power | Armaggon, Future Shark | {6}{B}{B} | rare | 2 |

### Q20: List All Decks for a User
```sql
SELECT d.deck_id, d.deck_name, d.deck_format, d.created_at
FROM deck d
JOIN app_user u ON d.user_id = u.user_id
WHERE u.username = 'leonardo_fan'
ORDER BY d.created_at DESC;
```
**Result:** 1 row returned

| deck_id | deck_name | deck_format | created_at |
|---------|-----------|-------------|------------|
| 1 | Turtle Power | Standard | 2026-03-27 18:27:42 |

### Q21: Get Total Card Count in a Deck
```sql
SELECT d.deck_name, d.deck_format, SUM(dc.qty) AS total_cards
FROM deck d
JOIN deck_contains dc ON d.deck_id = dc.deck_id
WHERE d.deck_name = 'Turtle Power'
GROUP BY d.deck_name, d.deck_format;
```
**Result:** 1 row returned

| deck_name | deck_format | total_cards |
|-----------|-------------|-------------|
| Turtle Power | Standard | 6 |

### Q22: Update Quantity of a Card in a Deck (UPDATE)
```sql
UPDATE deck_contains
SET qty = 3
WHERE deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power')
  AND printing_id = '003265d9-b2fc-4916-afc8-53ed2d6aa053';
```
**Result:** 1 row affected

### Q23: Remove a Card from a Deck (DELETE)
```sql
DELETE FROM deck_contains
WHERE deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power')
  AND printing_id = '00436b30-d342-4c1d-81af-8f305bf53c86';
```
**Result:** 1 row affected

### Q24: Rename a Deck (UPDATE)
```sql
UPDATE deck
SET deck_name = 'Turtle Power v2'
WHERE deck_name = 'Turtle Power';
```
**Result:** 1 row affected

### Q25: Delete an Entire Deck (DELETE with CASCADE)
```sql
DELETE FROM deck
WHERE deck_name = 'Control Deck';
```
**Result:** 1 row affected (cascade also removes associated rows in deck_contains)


## 5. Sharing & Browsing Decks

These queries support the social features of browsing and viewing other users' decks.

### Q26: Browse All Decks from All Users
```sql
SELECT u.username, d.deck_name, d.deck_format, d.created_at
FROM deck d
JOIN app_user u ON d.user_id = u.user_id
ORDER BY d.created_at DESC;
```
**Result:** 1 row returned

| username | deck_name | deck_format | created_at |
|----------|-----------|-------------|------------|
| leonardo_fan | Turtle Power v2 | Standard | 2026-03-27 18:27:42 |

### Q27: View Another User's Deck Contents
```sql
SELECT u.username, d.deck_name, c.name, c.mana_cost, c.type_line, dc.qty
FROM deck_contains dc
JOIN deck d ON dc.deck_id = d.deck_id
JOIN app_user u ON d.user_id = u.user_id
JOIN printing p ON dc.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE u.username = 'leonardo_fan'
  AND d.deck_name = 'Turtle Power v2'
ORDER BY c.mana_value;
```
**Result:** 1 row returned

| username | deck_name | name | mana_cost | type_line | qty |
|----------|-----------|------|-----------|-----------|-----|
| leonardo_fan | Turtle Power v2 | Improvised Arsenal | {1}{R} | Artifact - Equipment | 3 |

### Q28: Find Which Users Own a Specific Card
```sql
SELECT u.username, o.qty
FROM owns o
JOIN app_user u ON o.user_id = u.user_id
JOIN printing p ON o.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE c.name = 'Improvised Arsenal';
```
**Result:** 1 row returned

| username | qty |
|----------|-----|
| leonardo_fan | 6 |


## 6. Advanced Queries / Analytics

These queries provide analytical insights for users managing their collections and decks.

### Q29: Mana Curve of a Deck
```sql
SELECT c.mana_value, SUM(dc.qty) AS card_count
FROM deck_contains dc
JOIN printing p ON dc.printing_id = p.printing_id
JOIN card c ON p.oracle_id = c.oracle_id
WHERE dc.deck_id = (SELECT deck_id FROM deck WHERE deck_name = 'Turtle Power v2')
GROUP BY c.mana_value
ORDER BY c.mana_value;
```
**Result:** 1 row returned

| mana_value | card_count |
|------------|------------|
| 2.0 | 3 |

### Q30: Find Cards in Collection That Are NOT in Any Deck
```sql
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
```
**Result:** 1 row returned

| name | set_name | qty |
|------|----------|-----|
| Armaggon, Future Shark | Teenage Mutant Ninja Turtles | 2 |

### Q31: Delete a User (CASCADE Removes All Associated Data)
```sql
DELETE FROM app_user
WHERE username = 'aang_player';
```
**Result:** 1 row affected (cascade also deletes the user's rows in owns, deck, and deck_contains)


## Test Summary

All 31 queries were executed against a live PostgreSQL database and verified using an automated test script (`test_queries.py`).

**Result: 37/37 tests passed, 0 failed.**

The queries cover all major application features: card searching/filtering, user management, collection tracking, deck building, deck sharing, and analytics. They include a mix of SELECT, INSERT, UPDATE, and DELETE operations across all 8 tables in the database schema.
