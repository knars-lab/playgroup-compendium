import io
import os
import discord
import asyncio
from discord import app_commands
from dotenv import load_dotenv
from collection import *

# functions
def export_cards() -> str:
    """Return the entire shared collection as ManaBox CSV text.

    The Collection is created inside this function so the sqlite connection
    belongs to the worker thread that uses it, and is closed afterwards.
    """
    collection = Collection(DB_PATH)
    try:
        return collection.get_collection()
    finally:
        collection.con.close()

def import_cards(data: bytes, user_id: int) -> None:
    """Import cards as ManaBox csv and merge with the collection

    """
    collection = Collection(DB_PATH)
    try:
        collection.add_cards(io.BytesIO(data), user_id)
    finally:
        collection.con.close()


# Load globals from the .env file
load_dotenv()
token = os.getenv("DISCORD_TOKEN")

# The server (guild) the slash commands are registered to.
GUILD = discord.Object(id=int(os.getenv("GUILD_ID")))

# Create the bot client with default intents
client = discord.Client(intents=discord.Intents.default())

# The command tree holds all slash commands for this bot
tree = app_commands.CommandTree(client)

# ---- Discord layer ----
@client.event
async def on_ready():
    # Runs once the bot has connected to Discord.
    # Syncs the slash commands to the guild so they show up in the server.
    await tree.sync(guild=GUILD)
    print(f"Logged in as {client.user}")


# /add: lets a user upload their cards so they become part of the shared
# collection
@tree.command(name="add",
              description="Add your cards from a ManaBox .csv file",
              guild=GUILD)
@app_commands.describe(file="Your ManaBox collection export (.csv)")
async def add(interaction: discord.Interaction, file: discord.Attachment):

    # give user time to respond
    await interaction.response.defer(ephemeral=True)

    if not file.filename.lower().endswith(".csv"):
        await interaction.followup.send("Please upload a .csv file.")
        return

    # Check the size reported by Discord BEFORE downloading the file.
    if file.size > MAX_FILE_SIZE:
        await interaction.followup.send("That file is too large (max 5 MB).")
        return

    try:
        # Download the attachment as raw bytes (async, so the bot stays
        # responsive while the download runs).
        data = await file.read()
        await asyncio.to_thread(import_cards, data, interaction.user.id)

    except ValueError as e:
        await interaction.followup.send(str(e))
        return

    except Exception as e:
        # Anything unexpected (database error, corrupt file, ...). Give the
        # user a generic message and log the real error for the developer.
        await interaction.followup.send(
            "Something went wrong while processing that file."
        )
        print(f"/add failed for user {interaction.user.id}: {e!r}")
        return

    # Only reached if nothing above returned early, so the import succeeded.
    await interaction.followup.send("Your cards were added to the collection.")


@tree.command(name="export",
              description="Download the whole shared collection as a ManaBox .csv",
              guild=GUILD)
async def export(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)

    try:
        csv_text = await asyncio.to_thread(export_cards)
    except Exception as e:
        await interaction.followup.send("Something went wrong while exporting.")
        print(f"/export failed for user {interaction.user.id}: {e!r}")
        return

    file = discord.File(io.BytesIO(csv_text.encode("utf-8")),
                        filename="collection.csv")
    await interaction.followup.send("Here is the shared collection:", file=file)


if __name__ == "__main__":
    client.run(token)