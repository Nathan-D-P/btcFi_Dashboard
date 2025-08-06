from fetchers.babylon import fetch_babylon_apy
from fetchers.defillama import fetch_defillama
import sqlite3
from datetime import datetime

DB_PATH = "data/btcfi.db"
MIN_APY_THRESHOLD = 0.01  # 1%

def update_db(pools):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    timestamp = datetime.utcnow().isoformat()
    inserts = 0

    for p in pools:
        symbol = p["symbol"]
        current_apy = round(float(p["apy"]), 6)

        # Skip near-zero APY unless it's Babylon
        if "babylon" not in symbol.lower() and abs(current_apy) < MIN_APY_THRESHOLD:
            continue

        # Get last APY for the symbol
        cur.execute("""
            SELECT apy FROM pools
            WHERE symbol = ?
            ORDER BY timestamp DESC
            LIMIT 1
        """, (symbol,))
        row = cur.fetchone()
        last_apy = row[0] if row else None

        # Insert only if APY has changed significantly
        if last_apy is None or round(float(last_apy), 6) != current_apy:
            cur.execute("""
                INSERT INTO pools (symbol, project, apy, timestamp, risk, chain, tvlUsd)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                symbol,
                p["project"],
                current_apy,
                timestamp,
                p.get("risk", "")[0] if isinstance(p.get("risk", ""), tuple) else p.get("risk", ""),
                p.get("chain", ""),
                p.get("tvlUsd", 0)
            ))
            inserts += 1

    # Prune old data
    cur.execute("DELETE FROM pools WHERE timestamp < datetime('now', '-30 days')")
    conn.commit()
    conn.close()

    print(f"✅ Inserted {inserts} new entries at {timestamp}")
    print("🧹 Pruned entries older than 30 days")

if __name__ == "__main__":
    all_pools = []
    all_pools += fetch_babylon_apy()
    all_pools += fetch_defillama()
    update_db(all_pools)
