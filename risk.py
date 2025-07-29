def score_risk_from_defillama(pool):
    score = 0

    if pool.get("tvlUsd", 0) > 10_000_000:
        score += 1

    if pool.get("sigma", 999) < 5:
        score += 1

    if pool.get("ilRisk", "yes") == "no":
        score += 1

    if pool.get("exposure") == "single":
        score += 1

    if not pool.get("outlier", True):
        score += 1

    shady_projects = {"anonfi", "babyweth", "rektswap"}  # expand as needed
    if pool.get("project", "").lower() not in shady_projects:
        score += 1

    if score >= 5:
        return "Low"
    elif score >= 3:
        return "Medium"
    return "High"
