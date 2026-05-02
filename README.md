# MTGCollection
MTG Collection Tracker

The application is a web-based Magic the Gathering collection tracking and deck
building system that integrates publicly available card meta data from an external
open data source (Scryfall). The external data provides information about all
MTG cards and their different printing versions, including card names, expansion
sets, mana costs, card types, subtypes and artwork variations. This data is
imported into the applications database and used for searching and filtering while
user specific data is stored and managed separately.

Users interact with the program through a website where they can search and
filter the card catalog by criteria such as card name, set, mana value, card type,
and creature subtype. Users will be able to create an account and can record
which specific card printings they own and how many copies of said version they
have. This allows for the system to maintain a personalized card collection for
each user without modifying the shared card catalog.
The application also allows users to create and manage decks. Each deck
belongs to a single user and contains multiple cards with specified quantities.
The system records the relationship between decks and card printings, allowing
the same card to appear in multiple decks and in different qualities. The
application can display deck summaries and basic statistics to help users
organize and manage their decks. Additionally we would like it if others could
view other people's decks.


How to Implement the Database using Visual Studio Code (Windows and pgAdmin):
1.  Download Git Bash
    https://git-scm.com/install/windows

2.  Open the repository in Visual Studio Code, then open the VS Code terminal.

3.  In the terminal, create a new shell by clicking the dropdown list, called 'Launch Profile', next to '+' on the top-right corner of the terminal. 
    You should see 'Git Bash'. Click 'Git Bash'. This should create a new bash shell.

4.  In the 'Git Bash' terminal, type 'ls' and make sure you are in the repository.
    If you are not in the repository, use 'cd' to get into it.

5.  Now, make sure you have pgAdmin installed. In the 'database.py' file, you will see 'conn = psycopg2.connect(...)'. 
    Make sure the parameters match your postgreSQL server.
    If you do not know how to make a postgreSQL server using pgAdmin, check out this link: https://www.youtube.com/watch?v=oWsAYx2R9RI

6.  Go back to the repository in VS Code. In the bash terminal, type in 'python3 -m venv .venv' the terminal. 
    This will create an environment path for the repository.

7.  Once the venv file is created, type 'source .venv/Scripts/activate' in the terminal. 
    You should see that you are now in the environment path.

8.  Type in 'pip install requests psycopg2'. 
    If you do not have pip, please install it.

9.  Finally, type in 'python3 database.py' into the terminal. It should execute the file. 
    To make sure it worked, go to pgAdmin and refresh the tables. 
    You should see all the tables. Additionally, using the pgAdmin query tool, query the database to see if the values were implemented.
    If you use 'SELECT' for each table (mtg_set, card, printing), the amount of table rows returned should be 3, 744, and 1117, respectively.

---

## Configuring the database via `.env`

Both `database.py` (the loader) and `app.py` (the Flask backend) read connection
settings from environment variables. They will also auto-load a `.env` file in
the project root via `python-dotenv`, so you can keep credentials out of the
shell and out of git.

### 1. Create your `.env`

Copy the template and edit it:

```bash
cp .env.example .env
```

`.env` is listed in `.gitignore` — never commit it.

### 2. Pick a connection mode

The scripts check for `DATABASE_URL` first. If it is set, it wins and the
individual `PG*` variables are ignored.

**Option A — local Postgres (individual vars):**

```env
PGHOST=localhost
PGPORT=5432
PGDATABASE=Scryfall
PGUSER=postgres
PGPASSWORD=postgres
PGSSLMODE=prefer
```

**Option B — hosted Postgres / Neon (single URL):**

```env
DATABASE_URL=postgresql://<user>:<password>@<host>/<db>?sslmode=require
```

For Neon, copy the connection string from the Neon dashboard
(Project → Connection Details → "Connection string"). It already includes
`sslmode=require` and the pooler host.

### 3. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows (Git Bash): source .venv/Scripts/activate
pip install -r requirements.txt
```

### 4. Load the schema and seed data

```bash
python3 database.py
```

This runs `412DDL.ddl` to create the tables, then inserts rows from
`mtg_set.csv`, `card.csv`, and `printing.csv`. Expected row counts after a
clean load: `mtg_set` = 3, `card` = 744, `printing` = 1117.

> Re-running `database.py` against a database that already has data will fail
> on duplicate primary keys. Drop or truncate the tables first, or run against
> an empty database.

### 5. Run the app

```bash
python3 app.py
```

The Flask backend will use the same `.env` automatically.

## Migrating from local Postgres to Neon

Because `database.py` rebuilds everything from the DDL + CSVs, the migration
is just "point at Neon and re-run":

1. Create a Neon project and copy its connection string.
2. Put it in `.env` as `DATABASE_URL=...` (this overrides the `PG*` vars).
3. Run `python3 database.py`. This creates the schema and loads all card data
   into Neon.
4. Run `python3 app.py` to verify the backend connects.

If you ever paste a Neon connection string somewhere public (chat, screenshot,
commit), rotate the password from the Neon console immediately — the role
password is the only credential protecting the database.

