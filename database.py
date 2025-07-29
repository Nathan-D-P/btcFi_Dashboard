import sqlite3
from datetime import datetime

DB_PATH = "data/btcfi.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS pools (
                id INTEGER PRIMARY KEY,
                symbol TEXT,
                project TEXT,
                apy REAL,
                timestamp TEXT
            )
        ''')
        conn.commit()

def insert_pool(symbol, project, apy):
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("INSERT INTO pools (symbol, project, apy, timestamp) VALUES (?, ?, ?, ?)",
                  (symbol, project, apy, datetime.utcnow().isoformat()))
        conn.commit()

def get_all_pools():
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("SELECT symbol, project, apy, timestamp FROM pools ORDER BY timestamp DESC")
        rows = c.fetchall()
    return [{"symbol": r[0], "project": r[1], "apy": r[2], "timestamp": r[3]} for r in rows]
