import sqlite3

DB_PATH = "data/chinook.db"

# w6 - plain python function to get table columns from sqlite database
def get_table_columns(table: str) -> dict:
    conn = sqlite3.connect(DB_PATH)
    try:
        exists = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name = ?", (table,)
        ).fetchone()
        if not exists:
            return {"error": f"no such table: {table}"}
        rows = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    finally:
        conn.close()
    return {"table": table, "columns": [{"name": r[1], "type": r[2]} for r in rows]}