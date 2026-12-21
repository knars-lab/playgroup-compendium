import pandas as pd
import sqlite3
from config import MANABOX_HEADERS, COLUMNS
from queries import *

class Collection:
    """Shared card collection stored in a SQLite database.

       All cards live in the "compendium" table, told apart by user-id, copies
       the same cards have multiple entries if connected to another user-id.
       Changes are before merging or removal first saved tp a staging table
       "staging_compendium"
       Each instance owns one sqlite connection, so create it and close it
       in the same thread (see import_cards / export_cards in the bot file).
       """
    def __init__(self, db_path):
        self.con = sqlite3.connect(db_path)
        self._init_tables()

    def _init_tables(self):
        """Create the compendium and reservations tables if missing.
        """
        self.con.executescript(SCHEMA_COMPENDIUM.format(temp="",
                                                        name="compendium"))
        self.con.executescript(SCHEMA_RESERVATIONS)

    def _header_check(self, df):
        """Verify the CSV is in ManaBox csv format by checking the header.

        Compares the column names to MANABOX_HEADERS (names and order).
        Raises a ValueError if they differ, which the bot shows directly
        to the user.
        """
        if list(df.columns) != MANABOX_HEADERS:
            raise ValueError(
                "This doesn't look like a ManaBox export (headers don't match).")

    def _stage(self, csv_file, user_id):
        """Load uploaded CSV into staging table.
        Steps: read the CSV, validate the headers, tag every row with the
        uploading user's id, then bulk-insert the rows into
        staging_compendium. The staging table is a TEMP table, so it only
        exists on this connection and disappears when it closes.
        """
        df = pd.read_csv(csv_file)

        # Reject files that are not in ManaBox format
        self._header_check(df)

        # Add user-id column
        df["user_id"] = user_id

        # put the columns in database order
        df = df[COLUMNS]

        # Convert the rows to tuples
        rows = list(df.itertuples(index=False, name=None))

        # Create the temporary staging table (same layout as compendium)
        self.con.executescript(SCHEMA_COMPENDIUM.format(
            temp="TEMP", name="staging_compendium"))

        # Make sure it is empty, in case this connection staged before
        self.con.execute(QUERY_CLEAR_STAGING)

        self.con.executemany(QUERY_INSERT_STAGING, rows)
        self.con.commit()

    def _merge(self):
        """Add the staged cards to the compendium.

        New cards are inserted. If the user already owns a card with the
        same key, the quantities are added together instead of creating a duplicate row.
        Afterwards the staging table is emptied.
        """
        # commit on success, rollback if anything inside raises
        with self.con:
            self.con.execute(QUERY_MERGE)
            self.con.execute(QUERY_CLEAR_STAGING)


    def _remove(self):
        """Subtract the staged cards from the compendium.

        Matches staged rows to compendium rows on KEY and lowers the
        quantity. Rows that reach 0 are deleted, then the
        staging table is emptied.
        """
        with self.con:
            with self.con:
                self.con.execute(QUERY_REMOVE)
                self.con.execute(QUERY_DELETE_EMPTY)
                self.con.execute(QUERY_CLEAR_STAGING)

    def _check_removable(self):
        """Make sure every staged card can be removed.

        Collects the staged cards the user doesn't own, or owns too few
        copies of. Raises a ValueError listing those cards (by name, or
        by Scryfall ID if the name is missing).
        """
        missing = self.con.execute(QUERY_CHECK_REMOVABLE).fetchall()
        if missing:
            # "name or scry_id": fall back to the ID when the name is empty
            names = ", ".join(name or scry_id for name, scry_id in missing)
            raise ValueError(f"Not enough copies or not owned: {names}")

    def add_cards(self, csv_file, user_id):
        """Add a user's cards from a ManaBox CSV to the shared collection.

        ARGS:
            csv_file: file-like object (e.g. io.BytesIO) containing the CSV.
            user_id:  Discord ID of user.

        Raises ValueError if the file isn't a valid ManaBox export.
               """
        # load csv into stage table
        self._stage(csv_file, user_id)
        # merge stage table with compendium tabel
        self._merge()

    def remove_cards(self, csv_file, user_id):
        """Remove a user's cards (listed in a ManaBox CSV) from the collection.

        Raises ValueError if the file is invalid or the user doesn't own
        enough copies. In that case nothing is removed and the staging
        table is cleaned up before the error is re-raised.
        """
        # load the CSV into the staging table
        self._stage(csv_file, user_id)
        try:
            # verify ownership, then subtract
            self._check_removable()
            self._remove()
        except Exception:
            self.con.execute(QUERY_CLEAR_STAGING)
            self.con.commit()
            raise
    def get_collection(self):
        """Return the whole shared collection as ManaBox-format CSV text.

        Includes all users' cards, sorted by name, set and collector
        number. The user_id column is dropped so the output matches the
        original ManaBox column layout.
        """
        df = pd.read_sql_query(
            'SELECT * FROM compendium ORDER BY "Name", "Set code", "Collector number"',
            self.con,
        )
        df = df[MANABOX_HEADERS]  # drops user_id, keeps ManaBox order
        return df.to_csv(index=False)



