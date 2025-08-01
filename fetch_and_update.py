MIN_APY_THRESHOLD = 0.01  # adjust as needed, 1%

for p in pools:
    symbol = p["symbol"]
    current_apy = round(float(p["apy"]), 6)

    # Skip values too close to zero
    if abs(current_apy) < MIN_APY_THRESHOLD:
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

    # Skip insert if APY hasn't changed significantly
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
