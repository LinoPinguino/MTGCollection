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
