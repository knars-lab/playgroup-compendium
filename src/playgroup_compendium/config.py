# ---------------------------------------------------------------------------
# Settings and column definitions shared by the whole project.
# ---------------------------------------------------------------------------

from pathlib import Path

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB upload limit

# Store the database in <project-root>/data/, regardless of where the bot
# is launched from. config.py lives at src/playgroup_compendium/, so
# parents[2] is the project root.
_DB_DIR = Path(__file__).resolve().parents[2] / "data"
_DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = _DB_DIR / "compendium.db"

MANABOX_HEADERS = [
    "Name", "Set code", "Set name", "Collector number", "Foil", "Rarity",
    "Quantity", "ManaBox ID", "Scryfall ID", "Purchase price", "Misprint",
    "Altered", "Signed", "Condition", "Language", "Proxy",
    "Purchase price currency", "Added",
]

# All columns in the database
COLUMNS = ["user_id"] + MANABOX_HEADERS

KEY = ["user_id", "Scryfall ID", "Foil", "Condition", "Language"]

