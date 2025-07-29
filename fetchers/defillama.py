import requests
from risk import score_risk_from_defillama

def is_btc_pool(pool):
    symbol = pool.get("symbol", "").upper()
    return any(token in symbol for token in ["BTC", "WBTC", "sBTC", "tBTC", "cbBTC", "eBTC"])

def fetch_defillama():
    url = "https://yields.llama.fi/pools"
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()["data"]

        pools = []
        for p in data:
            if is_btc_pool(p) and p.get("apy") is not None:
                risk = score_risk_from_defillama(p)
                pools.append({
                    "symbol": p["symbol"],
                    "project": p["project"],
                    "apy": float(p["apy"]),
                    "risk": risk,
                    "chain": p.get("chain", ""),       # ✅ add chain
                    "tvlUsd": p.get("tvlUsd", 0.0)     # ✅ add TVL
                })

        print(f"✅ Loaded {len(pools)} BTCFi pools from DeFiLlama")
        return pools

    except Exception as e:
        print(f"❌ Error fetching DeFiLlama pools: {e}")
        return []


def fetch_total_btcfi_tvl():
    try:
        url = "https://yields.llama.fi/chart/bitcoin"
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()

        # Get the most recent datapoint (they're sorted oldest -> newest)
        last = data["data"][-1]  # {'timestamp': ..., 'tvl': ..., 'apy': ...}

        print(f"✅ BTCFi TVL (DeFiLlama): ${last['tvl']:,}")
        return last["tvl"]
    except Exception as e:
        print(f"❌ Error fetching BTCFi TVL from chart endpoint: {e}")
        return 0


