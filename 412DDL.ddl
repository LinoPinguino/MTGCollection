-- Drop tables in order if you want to rerun the ddl script (Only for rerunning)
DROP TABLE IF EXISTS deck_contains;
DROP TABLE IF EXISTS owns;
DROP TABLE IF EXISTS deck;
DROP TABLE IF EXISTS printing;
DROP TABLE IF EXISTS card;
DROP TABLE IF EXISTS mtg_set;
DROP TABLE IF EXISTS app_user;

-- Users Table
CREATE TABLE app_user (
    user_id       BIGSERIAL PRIMARY KEY,		-- Auto incrementing integer(maybe change)
    username      VARCHAR(50) NOT NULL UNIQUE,  -- Up to 50 char(Max), required, no duplicates
    email         VARCHAR(255) NOT NULL UNIQUE, -- Up to 255 char, required, no duplicates
    password_hash TEXT NOT NULL					-- Unlimited length string
);

-- Set Releases Table
CREATE TABLE mtg_set (
    set_code      VARCHAR(10) PRIMARY KEY,
    set_name      VARCHAR(100) NOT NULL,
    release_date  DATE							-- Date Values saved like '2021-08-18'
);

-- Card Table
CREATE TABLE card (
    oracle_id     UUID PRIMARY KEY,				-- This is Scryfalls unique ID per card
    name          VARCHAR(255) NOT NULL,
    type_line     TEXT,
    mana_cost     VARCHAR(100),
    oracle_text   TEXT,
    mana_value    NUMERIC(4,1)					-- Up to 4 digits total, 1 decimal place
												-- (will adjust once I see scryfall API more)
);

-- Printings of Cards Table
CREATE TABLE printing (
    printing_id       UUID PRIMARY KEY,			
    oracle_id         UUID NOT NULL,
    set_code          VARCHAR(10) NOT NULL,
    collector_number  VARCHAR(20),
    rarity            VARCHAR(20),
    artist            VARCHAR(255),
    image_url         TEXT,

    CONSTRAINT fk_printing_card					-- fk stands for foreign key LOL
        FOREIGN KEY (oracle_id)
        REFERENCES card (oracle_id)				-- Every printing MUST connect with a real card
        ON UPDATE CASCADE						-- When parent updated, children updated
        ON DELETE RESTRICT,						-- Cannot delete parent row if children still 
												-- referencing it.

    CONSTRAINT fk_printing_set
        FOREIGN KEY (set_code)
        REFERENCES mtg_set (set_code)			-- Every printing MUST belong to a set
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT uq_printing_set_collector		-- This is to prevent duplicates from appearing
        UNIQUE (set_code, collector_number)
);

-- Decks Table
CREATE TABLE deck (
    deck_id       BIGSERIAL PRIMARY KEY,
    user_id       BIGINT NOT NULL,
    deck_name     VARCHAR(100) NOT NULL,
    deck_format   VARCHAR(50) NOT NULL,
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_deck_user
        FOREIGN KEY (user_id)
        REFERENCES app_user (user_id)			-- Every deck belongs to a user
        ON UPDATE CASCADE
        ON DELETE CASCADE						-- If user is deleted so is their decks
);


-- User collection with printings
CREATE TABLE owns (
    user_id       BIGINT NOT NULL,
    printing_id   UUID NOT NULL,
    qty           INTEGER NOT NULL DEFAULT 1,	-- Whenever you add a card to collection
												-- default is qty 1 per card. # of copies

    PRIMARY KEY (user_id, printing_id),			-- One row per user, printing. Pervents same user
												-- owning same printing twice in seperate rows
    CONSTRAINT fk_owns_user
        FOREIGN KEY (user_id)
        REFERENCES app_user (user_id)			-- Every row in 'owns' must be a valid user
        ON UPDATE CASCADE					
        ON DELETE CASCADE,						-- WHen a user is deleted so is apperance on this
												-- Table
    CONSTRAINT fk_owns_printing
        FOREIGN KEY (printing_id)
        REFERENCES printing (printing_id)		-- Every owned card MUST be a real printing
        ON UPDATE CASCADE
        ON DELETE CASCADE,

    CONSTRAINT chk_owns_qty						-- Check to make sure if there is a card mentioned
        CHECK (qty >= 0)						-- there is atleast 1 card.
);

-- Deck contents, contained card printings
CREATE TABLE deck_contains (
    deck_id       BIGINT NOT NULL,
    printing_id   UUID NOT NULL,
    qty           INTEGER NOT NULL DEFAULT 1,

    PRIMARY KEY (deck_id, printing_id),			-- Same thing as before, if a deck has a printing
												-- of a card it only takes 1 row
    CONSTRAINT fk_deck_contains_deck
        FOREIGN KEY (deck_id)
        REFERENCES deck (deck_id)				-- Every deck being referenced must be real
        ON UPDATE CASCADE
        ON DELETE CASCADE,						-- If deck deleted, delete contents from table 

    CONSTRAINT fk_deck_contains_printing
        FOREIGN KEY (printing_id)
        REFERENCES printing (printing_id)		-- Every printing referenced must be real
        ON UPDATE CASCADE
        ON DELETE CASCADE,

    CONSTRAINT chk_deck_contains_qty			-- Every row must have atleast 1 card
        CHECK (qty > 0)							-- (If printing in row there is atleast 1 of it)
);

-- Indexes for searching and joins
CREATE INDEX idx_card_name ON card(name);
CREATE INDEX idx_card_mana_value ON card(mana_value);
CREATE INDEX idx_printing_oracle_id ON printing(oracle_id);
CREATE INDEX idx_printing_set_code ON printing(set_code);
CREATE INDEX idx_deck_user_id ON deck(user_id);