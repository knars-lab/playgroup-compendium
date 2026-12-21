# All SQL for the bot: table schemas and query constants.

from config import COLUMNS, KEY

# Schema for the complete collection
SCHEMA_COMPENDIUM = """
CREATE {temp} TABLE IF NOT EXISTS {name} (
    user_id                    INTEGER NOT NULL,
    "Name"                     TEXT,
    "Set code"                 TEXT,
    "Set name"                 TEXT,
    "Collector number"         TEXT,
    "Foil"                     TEXT NOT NULL,
    "Rarity"                   TEXT,
    "Quantity"                 INTEGER NOT NULL CHECK ("Quantity" >= 0),
    "ManaBox ID"               INTEGER,
    "Scryfall ID"              TEXT NOT NULL,
    "Purchase price"           REAL,
    "Misprint"                 INTEGER,
    "Altered"                  INTEGER,
    "Signed"                   INTEGER,
    "Condition"                TEXT NOT NULL,
    "Language"                 TEXT NOT NULL,
    "Proxy"                    INTEGER,
    "Purchase price currency"  TEXT,
    "Added"                    TEXT,
    PRIMARY KEY (user_id, "Scryfall ID", "Foil", "Condition", "Language")
);
"""

# schema for the reservation tabel
SCHEMA_RESERVATIONS = """
    CREATE TABLE IF NOT EXISTS reservations (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id     INTEGER NOT NULL,
        requester_id INTEGER NOT NULL,
        scryfall_id  TEXT    NOT NULL,
        quantity     INTEGER NOT NULL
);
"""

# Helper pieces
_COLS = ",".join(f'"{c}"' for c in COLUMNS)

_KEY = ",".join(f'"{k}"' for k in KEY)

# matches a staged row to its row in the compendium
_MATCH_STAGING = " AND ".join(
    f'staging_compendium."{k}" = compendium."{k}"' for k in KEY)

_MATCH_ALIAS = " AND ".join(f'c."{k}" = s."{k}"' for k in KEY)

# Queries
# Add the staged cards to the compendium (an "upsert"): new cards are
# inserted, and if the user already has the same card (same KEY) the
# quantities are added together.
# "WHERE true" is only there so SQLite doesn't mistake ON CONFLICT for
# part of a join.
QUERY_MERGE = f"""
    INSERT INTO compendium ({_COLS})
    SELECT {_COLS} FROM staging_compendium WHERE true
    ON CONFLICT ({_KEY})
    DO UPDATE SET "Quantity" = "Quantity" + excluded."Quantity"
"""

# Subtract the staged quantities from the matching compendium rows.
# MAX(0, ...) makes sure the quantity never goes below zero.
# UPDATE ... FROM needs SQLite 3.33 or newer.
QUERY_REMOVE = f"""
    UPDATE compendium
    SET "Quantity" = MAX(0, compendium."Quantity" - staging_compendium."Quantity")
    FROM staging_compendium
    WHERE {_MATCH_STAGING}
"""

# Remove rows that reached quantity 0 after a removal.
QUERY_DELETE_EMPTY = 'DELETE FROM compendium WHERE "Quantity" = 0'

# Empty the staging table.
QUERY_CLEAR_STAGING = "DELETE FROM staging_compendium"

# Find staged cards that can NOT be removed: the user either doesn't own the
# card at all (LEFT JOIN finds no match, so c.user_id is NULL) or owns fewer
# copies than they want to remove.
QUERY_CHECK_REMOVABLE = f"""
    SELECT s."Name", s."Scryfall ID"
    FROM staging_compendium s
    LEFT JOIN compendium c ON {_MATCH_ALIAS}
    WHERE c.user_id IS NULL OR c."Quantity" < s."Quantity"
"""

# Read the whole sorted collection.
QUERY_EXPORT = """
    SELECT * FROM compendium
    ORDER BY "Name", "Set code", "Collector number"
"""

# Insert one staged row. One "?" per column in COLUMNS.
QUERY_INSERT_STAGING = (
    "INSERT INTO staging_compendium VALUES ("
    + ",".join("?" * len(COLUMNS))
    + ")"
)