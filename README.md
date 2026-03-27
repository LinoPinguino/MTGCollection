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
