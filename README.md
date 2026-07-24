# UnitUp Data Assistant

Ask leasing data questions in plain English, no SQL knowledge needed to use
it (though you'll learn SQL by watching what it generates).

Ships with fictional sample data by default, so it's safe to share and run
publicly. Swap in your own real business data locally without ever exposing
it, see "Using your own data" below.

## How it works

1. Your question goes to an AI model, along with a description of the
   database's structure (not the actual data, just the shape of it).
2. The model writes a SQL query to answer it.
3. The query runs against `unitup.db` (a local SQLite file, nothing leaves
   your machine except the question and the schema description).
4. The raw results go back to the model, which turns them into a
   plain-English answer.

## Using your own data

This repo ships with `sample_data.py`, entirely fictional buildings and
clients, safe to run and share. To use your own real data instead:

1. Create a file called `my_data.py` in this folder (it's already listed
   in `.gitignore`, so it can never accidentally get committed or pushed)
2. Give it the same two variables as `sample_data.py`: `BUILDINGS_RAW` and
   `DEALS_RAW`, in the same format, just with your real data
3. Run `python3 build_db.py`, it automatically detects and prefers
   `my_data.py` over the sample data if the file exists

## Setup

Two ways to run this: OpenAI's API (a fraction of a cent per question), or
a fully local model via Ollama (free, no API key, no internet needed after
setup). Pick one.

### Option A — OpenAI (default)

1. Install dependencies:
   ```
   pip install openai --break-system-packages
   ```

2. Get an API key at platform.openai.com (or use the same one from your
   other projects).

3. Set it as an environment variable:
   ```
   export OPENAI_API_KEY="sk-your-key-here"
   ```

### Option B — Local AI via Ollama (no API key, fully offline)

1. Install Ollama from https://ollama.com/download
2. Pull a model (this downloads it once, then it runs entirely on your
   machine):
   ```
   ollama pull llama3.1
   ```
3. Install the Python client:
   ```
   pip install ollama --break-system-packages
   ```
4. Tell the tool to use it instead of OpenAI:
   ```
   export LLM_BACKEND="ollama"
   export OLLAMA_MODEL="llama3.1"
   ```

Everything else (`build_db.py`, `ask.py`) works identically either way,
the tool automatically checks `LLM_BACKEND` and routes to whichever one
you've configured. Worth knowing: local models are generally weaker at
precise SQL generation than OpenAI's, so answers may be less reliable,
that trade-off is the price of running for free with no API key.

4. Build the database (only needs to be run once, or again if you update
   the data in build_db.py):
   ```
   python3 build_db.py
   ```

5. Start asking questions:
   ```
   python3 ask.py
   ```

## Example questions to try

- "Which buildings have a 1 bedroom under $1600?"
- "How many deals has Hamdi Bouzidi closed?"
- "What's the average rent for studios across all buildings?"
- "Which deals were refused by the tenant?"
- "List every deal at Edison, sorted by rent"
- "Which leasing agent has the most closed deals?"

## Learning SQL from this

Every time you ask a question, the tool prints the actual SQL query it
generated before showing you the answer. Read those, that's where the real
SQL learning happens, seeing what a WHERE clause looks like for "under
$1600", or what a GROUP BY looks like for "which agent has the most deals",
mapped directly to a question you actually asked in plain English.

## Updating the data

If you're using `my_data.py` (your real data), update the `BUILDINGS_RAW`
and `DEALS_RAW` lists there and rerun `python3 build_db.py`, it rebuilds
the database from scratch each time. Same process for `sample_data.py`
if you're just experimenting with the fictional demo data.

## Safety note

The tool only allows SELECT queries, it explicitly blocks INSERT, UPDATE,
DELETE, and DROP statements before running anything, so there's no risk of
it accidentally modifying your data.
