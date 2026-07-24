"""
Ask your UnitUp data questions in plain English.

Works with either:
  - OpenAI's API (default, needs an API key, costs a fraction of a cent per question)
  - A fully local model via Ollama (free, no API key, no internet needed after setup)

Setup — OpenAI (default):
    pip install openai --break-system-packages
    export OPENAI_API_KEY="sk-..."
    python build_db.py      # run once to create unitup.db
    python ask.py

Setup — Local AI via Ollama (no API key, runs entirely on your machine):
    1. Install Ollama: https://ollama.com/download
    2. Pull a model, e.g.:  ollama pull llama3.1
    3. pip install ollama --break-system-packages
    4. export LLM_BACKEND="ollama"
       export OLLAMA_MODEL="llama3.1"   # or whichever model you pulled
    5. python build_db.py
       python ask.py

Example questions:
    - "Which buildings have a 1 bedroom under 1600?"
    - "How many deals has Hamdi Bouzidi closed?"
    - "What's the average rent for studios across all buildings?"
    - "Which deals were refused by the tenant?"
"""

import os
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "unitup.db"

# ---- Backend selection ----
# Set LLM_BACKEND=ollama to run entirely locally, no API key, no internet
# needed after the model is pulled. Defaults to OpenAI if not set.
BACKEND = os.environ.get("LLM_BACKEND", "openai").lower()

if BACKEND == "ollama":
    import ollama
    OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1")
else:
    from openai import OpenAI
    OPENAI_MODEL = "gpt-5.4-nano"  # cheapest current model — plenty for SQL generation + short answers
    _openai_client = OpenAI()  # reads OPENAI_API_KEY from the environment


def chat(system: str, user: str, max_tokens: int = 500) -> str:
    """Send a system+user prompt to whichever backend is configured, return
    the plain text response. This is the one place that knows about the
    difference between OpenAI and a local Ollama model."""
    if BACKEND == "ollama":
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return response["message"]["content"].strip()
    else:
        response = _openai_client.chat.completions.create(
            model=OPENAI_MODEL,
            max_completion_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return response.choices[0].message.content.strip()


# The AI needs to know the shape of the data to write correct SQL.
# This is the same idea as Orizonz: give the model an accurate map of
# how the business's data is structured before asking it to reason over it.
SCHEMA_DESCRIPTION = """
You have access to a SQLite database called unitup.db with two tables:

TABLE: buildings
  - id (integer)
  - name (text) — building name
  - address (text)
  - promotion (text) — current leasing promotion, e.g. "1 month free"
  - application_standard (text) — credit/income requirement
  - studio_price, price_1bed, price_2bed, price_3bed, price_4bed (real, nullable)
    — monthly rent in CAD for that unit size, NULL if that size doesn't exist
    in the building

TABLE: deals
  - id (integer)
  - client_name (text)
  - unit_number (text)
  - building_name (text) — matches buildings.name loosely (not a strict foreign key,
    building names may be shortened, e.g. "Edison" vs "Edison 1133 av Viger E")
  - rent (real) — the actual rent for this specific deal
  - owner (text) — the leasing agent who owns this deal (may list multiple names
    separated by a comma if a deal is shared)
  - deal_stage (text) — one of: "Sent to LL", "sent to manager", "Closed and Won",
    "lease sent/signing apt confirmed", "refused by LL", "refused by tenant",
    "Invoiced"
  - unit_type (text) — "Studio", "1 bedroom", "2 bedrooms", "3 bedrooms", "4 bedrooms"
  - applied_date, move_in_date, closed_date (text, ISO format YYYY-MM-DD, nullable)
"""


def ask_llm_for_sql(question: str) -> str:
    """Turn a plain-English question into a single SQLite SELECT query."""
    system = (
        "You are a SQL assistant for a SQLite database. "
        + SCHEMA_DESCRIPTION
        + "\n\nRules:\n"
        "- Output ONLY a single valid SQLite SELECT statement, nothing else.\n"
        "- No explanations, no markdown code fences, no semicolon-separated "
        "multiple statements.\n"
        "- Never write INSERT, UPDATE, DELETE, or DROP — read-only queries only.\n"
        "- Use LIKE with wildcards for fuzzy matching on names, since building "
        "and client names are not always spelled consistently."
    )
    sql = chat(system, question, max_tokens=500)
    # Strip accidental markdown fences if the model adds them anyway
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql


def run_sql(sql: str):
    """Execute the generated SQL safely (read-only check + real execution)."""
    forbidden = ["insert", "update", "delete", "drop", "alter", "attach"]
    if any(word in sql.lower() for word in forbidden):
        raise ValueError("Refusing to run a non-SELECT statement for safety.")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql)
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


def ask_llm_to_explain(question: str, sql: str, rows: list) -> str:
    """Turn the raw SQL result rows into a plain-English answer."""
    system = (
        "You answer questions about a rental leasing business in plain, "
        "direct English based on SQL query results. Be concise. If the "
        "result set is empty, say so plainly rather than guessing."
    )
    user = (
        f"Question: {question}\n\n"
        f"SQL used: {sql}\n\n"
        f"Results: {rows}\n\n"
        "Answer the question in plain English based only on these results."
    )
    return chat(system, user, max_tokens=400)


def main():
    if not DB_PATH.exists():
        print("unitup.db not found — run `python build_db.py` first.")
        return

    backend_label = f"Ollama ({OLLAMA_MODEL}, local)" if BACKEND == "ollama" else f"OpenAI ({OPENAI_MODEL})"
    print(f"UnitUp Data Assistant — using {backend_label}")
    print("Ask a question in plain English (Ctrl+C to quit)\n")

    while True:
        try:
            question = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break
        if not question:
            continue

        try:
            sql = ask_llm_for_sql(question)
            print(f"  [SQL]: {sql}")
            rows = run_sql(sql)
            answer = ask_llm_to_explain(question, sql, rows)
            print(f"Assistant: {answer}\n")
        except Exception as e:
            print(f"  Error: {e}\n")


if __name__ == "__main__":
    main()
