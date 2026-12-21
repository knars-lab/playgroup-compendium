## Playgroup Compendium (WORK IN PROGRESS)
⚠️ PROJECT NOT USABLE YET

Playgroup Compendium is a passion project born out of a desire/necessity to make my Magic: The Gathering hobby more student-budget friendly and fun.

It is a Discord bot that allows playgroup members to interact with a shared database of their card collections. Players can retrieve the full database for deck building and feed their newly created deck lists to the bot. With a greedy algorithm, the bot then finds the smallest combination of players whose collections contain all the cards needed to complete the deck list. It reserves the corresponding card entries from those players and generates a pickup list (or a "please bring these to the next play session" list).

## Current Features
- Import individual card collections from ManaBox CSV into the shared database.
- Export the entire collection in ManaBox CSV format, ready to import into deckbuilding tools like Moxfield.

## Features in Development
- Users will be able to upload a decklist exported from Moxfield as a text file. A greedy algorithm will then determine which combination of playgroup members can provide all the required cards while minimising the number of people the user needs to collect cards from.
- Cards will be marked as reserved and owers be notified.
- Monthly data visualization report of the database, think of creature type distribution graphs, collection growth ect.

## Project structure

```text
playgroup-compendium/
|-- src/
|   `-- playgroup_compendium/
|       |-- __init__.py           
|       |-- config.py            # constants: DB_PATH, MAX_FILE_SIZE, MANABOX_HEADERS, COLUMNS, KEY
|       |-- queries.py           # table schemas + all SQL statements
|       |-- collection.py        # Collection class
|       |-- discord_bot.py       # Discord layer
|-- .env                         # secrets (git-ignored)
|-- .gitignore
|-- .python-version             
|-- pyproject.toml
|-- uv.lock                      
`-- README.md
```

## Installation

**Requirements:** [uv](https://docs.astral.sh/uv/), SQLite 3.33+, a Discord bot application.

### 1. Clone and install dependencies

```bash
git clone <repo-url> playgroup-compendium
cd playgroup-compendium
uv sync
```

`uv sync` creates `.venv/` from `pyproject.toml` and `uv.lock` and installs `discord.py`, `pandas` and `python-dotenv`.

### 2. Create the Discord bot

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications), open the Bot tab, add a bot and copy the token.
2. Under OAuth2 → URL Generator, select the `applications.commands` scope and invite the bot to your server.
3. Enable Developer Mode in Discord, right-click your server icon and choose Copy Server ID.

### 3. Configure `.env`

Create `.env` in the project root:

```dotenv
DISCORD_TOKEN=your-bot-token-here
GUILD_ID=your-numeric-server-id
```

### 4. Run

```bash
cd src/playgroup_compendium
uv run discord_bot.py
```

### 5. Hosting

I run it on a Raspberry Pi, but any always-on device running Linux should work. Use systemd, tmux or screen to keep the bot running in the background.
