from flask import Flask, jsonify, render_template_string
import sqlite3
import json

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>BTCFi Yield Dashboard</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap" rel="stylesheet">
  <style>
    body {
      font-family: 'Inter', sans-serif;
      background: #f7931a; /* Bitcoin orange */
      margin: 0;
      padding: 0;
      color: #fff; /* White text by default */
    }

    nav {
      position: sticky;
      top: 0;
      background: #fff;
      padding: 10px 20px;
      border-bottom: 1px solid #eee;
      z-index: 1000;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    nav a, nav strong {
      font-weight: 500;
      color: #333;
      text-decoration: none;
      margin: 4px 6px;
      display: inline-block;
    }

    @media (max-width: 600px) {
      nav {
        flex-direction: column;
        align-items: flex-start;
      }

      nav a, nav strong {
        margin: 6px 0;
        width: 100%;
      }
    }


    .container {
      max-width: 900px;
      margin: 20px auto;
      background: #ffffff;
      color: #000;
      padding: 30px;
      border-radius: 12px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.1);
    }

    body.dark-mode .container {
      background: #1e1e1e;
      color: #f0f0f0;
    }

    .overview-card {
      background: #ffffff;
      color: #000;
    }

    body.dark-mode .overview-card {
      background: #1e1e1e;
      color: #f0f0f0;
    }


    .section-title {
      font-size: 1.5em;
      margin: 30px 0 10px;
      color: #333;
      font-weight: 600;
    }
    .pool {
      display: flex;
      justify-content: space-between;
      padding: 12px 18px;
      border: 1px solid #eee;
      margin-bottom: 10px;
      border-radius: 8px;
      background: #fafafa;
    }
    .pool span {
      display: inline-block;
    }
    .apy {
      font-weight: 600;
      color: #2e7d32;
    }
    #filter-box, #project-filter-box {
      width: 100%;
      padding: 5px;
      margin-top: 5px;
      margin-bottom: 10px;
      font-size: 0.95em;
      border-radius: 6px;
      border: 1px solid #ccc;
    }
    .theme-toggle-wrapper {
    position: fixed;
    top: 20px;
    right: 20px;
    z-index: 1001;
    background: rgba(255, 255, 255, 0.8);
    padding: 6px 12px;
    border-radius: 8px;
    backdrop-filter: blur(4px);
  }

  </style>
</head>
<body>

  <style>
    .btcfi-sidebar {
      color: #000;
      position: fixed;
      top: 82px;
      left: 20px;
      width: 260px;
      max-width: 90vw;
      padding: 16px;
      background: white;
      border-radius: 12px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.1);
      font-family: 'Inter', sans-serif;
      font-size: 0.95em;
      z-index: 999;
      transition: transform 0.3s ease-in-out;
    }

    .btcfi-sidebar.dark-mode {
      background: #1e1e1e;
      color: #f0f0f0;
    }

    .btcfi-sidebar .learn-more {
      color: #388e3c;
      font-weight: 500;
      margin-top: 8px;
      display: inline-block;
      font-size: 0.88em;
    }

    @media (max-width: 768px) {
      .btcfi-sidebar {
        position: static;
        margin: 0 auto 20px auto;
        width: auto;
        border-radius: 8px;
        box-shadow: none;
        background: rgba(255,255,255,0.9);
      }
      .btcfi-sidebar.dark-mode {
        background: rgba(30,30,30,0.95);
      }
    }

      .babylon-sidebar {
      position: fixed;
      top: 290px;
      left: 20px;
      width: 260px;
      max-width: 90vw;
      padding: 16px;
      background: white;
      color: #000;
      border-radius: 12px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.1);
      font-family: 'Inter', sans-serif;
      font-size: 0.95em;
      z-index: 998;
      transition: transform 0.3s ease-in-out;
    }

    .babylon-sidebar.dark-mode {
      background: #1e1e1e;
      color: #f0f0f0;
    }

    @media (max-width: 768px) {
      .babylon-sidebar {
        position: static;
        margin: 10px auto 20px auto;
        width: auto;
        border-radius: 8px;
        box-shadow: none;
        background: rgba(255,255,255,0.9);
      }
      .babylon-sidebar.dark-mode {
        background: rgba(30,30,30,0.95);
      }
    }

    html {
    scroll-behavior: smooth;
  }

  [id] {
    scroll-margin-top: 70px; /* adjusts scroll to not be hidden under navbar */
  }

  .risk-info-container {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
  margin-bottom: 10px;
}

.tooltip-icon {
  position: relative;
  cursor: pointer;
  font-weight: bold;
}

.tooltip-icon .tooltip-text {
  visibility: hidden;
  width: 240px;
  background-color: #333;
  color: #fff;
  text-align: left;
  border-radius: 6px;
  padding: 8px 10px;
  position: absolute;
  z-index: 1;
  bottom: 120%;
  left: 50%;
  transform: translateX(-50%);
  opacity: 0;
  transition: opacity 0.3s;
  font-size: 0.85em;
}

.tooltip-icon:hover .tooltip-text {
  visibility: visible;
  opacity: 1;
}

.explanation-card {
  background: #fff;
  color: #000;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 20px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.05);
  font-size: 0.95em;
}

.learn-more {
  display: inline-block;
  margin-top: 8px;
  color: #388e3c;
  text-decoration: none;
  font-weight: 500;
}

body.dark-mode .explanation-card {
  background: #1e1e1e;
  color: #f0f0f0;
}

.learn-more {
  display: inline-block;
  margin-top: 8px;
  color: #2e7d32;
  font-weight: 500;
  text-decoration: none;
  font-size: 0.9em;
}

.pool-sections {
  display: flex;
  flex-wrap: wrap;
  gap: 40px;
  justify-content: space-between;
  align-items: flex-start;
  margin-top: 20px;
}

.defi-section,
.babylon-section {
  flex: 1 1 48%;
  min-width: 300px;
}

@media (max-width: 768px) {
  .defi-section,
  .babylon-section {
    flex: 1 1 100%;
  }
}

.roi-flex-group {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  flex-direction: row;
}

@media (max-width: 600px) {
  .roi-flex-group {
    flex-direction: column;
  }

  .roi-flex-group > div {
    width: 100%;
  }
}

.section-divider {
  border: none;
  height: 2px;
  background-color: #ccc;
  margin: 40px 0 20px 0;
  width: 100%;
}


  </style>


  <nav>
    <span>
      <img src="{{ url_for('static', filename='img/btc.png') }}" alt="BTC" style="height: 20px; vertical-align: middle; margin-right: 6px;">
      <strong>BTCFi Dashboard</strong>
    </span>
  
    <a href="#top-pools">🏆 Top Pools</a>
    <a href="#roi">📈 ROI Calculator</a>
    <a href="#babylon-pools">🔒 Babylon</a>
    <a href="#defi-pools">💱 DeFi Pools</a>
  </nav>

  <div class="container" id="top-pools-container">
    <h2 id="top-pools">🏆 Top BTCFi Pools Today</h2>
    <div id="top-pools-list">Loading...</div>
  </div>

<div class="container" id="roi">
  <h2>📈 ROI Calculator</h2>
  <div class="roi-flex-group">
    <div style="flex: 1;">
      <label>💰 Amount ($):</label><br>
      <input type="number" id="roi-amount" value="1000" style="width: 100%; padding: 10px;">
    </div>
    <div style="flex: 1;">
      <label>⏳ Duration (days):</label><br>
      <input type="number" id="roi-days" value="30" style="width: 100%; padding: 10px;">
    </div>
    <div style="flex: 1;">
      <label>🧪 Select Pool:</label><br>
      <select id="roi-pool" style="width: 100%; padding: 10px;"></select>
    </div>
  </div>
  <button onclick="calculateROI()" style="margin-top: 20px; padding: 12px 20px; font-size: 1em;">🔍 Calculate</button>
  <div id="roi-result" style="margin-top: 20px; font-weight: bold;"></div>
</div>

<div class="container">
  <div class="explanation-card">
    <strong>BTCFi</strong> refers to Bitcoin-based DeFi protocols enabling lending, staking, and yield strategies using BTC or BTC-derivatives. It bridges Bitcoin's security with DeFi innovation.
    <br><a href="https://iq.wiki/wiki/btcfi" target="_blank" class="learn-more">➕ Learn more</a>
  </div>

  <div class="explanation-card">
    <strong>Babylon</strong> enables native BTC staking with full custody using cryptographic proofs. It secures PoS chains using Bitcoin without bridging or wrapping.
    <br><a href="https://babylonlabs.io/" target="_blank" class="learn-more">🔗 Learn more</a>
  </div>

    <div class="babylon-section">
      <h2 class="section-title">🔒 Native BTC Staking (Babylon)</h2>
      <div id="babylon-pools">Loading...</div>
    </div>

    <hr class="section-divider">

  <h2>📊 BTCFi Pools</h2>
  <div class="pool-sections">
    <!-- Left: DeFi Pools -->
    <div class="defi-section">
      <h3 class="section-title">💱 DeFi BTCFi Pools</h3>
      <select id="filter-box"></select>
      <select id="project-filter-box"></select>
      <div class="risk-info-container">
      <label for="risk-filter-box">🛡️ Filter by Risk</label>
      <span class="tooltip-icon">❓
        <span class="tooltip-text">
            Risk levels are based on audits, TVL, volatility, code maturity, and other indicators.
          </span>
        </span>
      </div>
      <select id="risk-filter-box" style="margin-bottom: 20px;">
        <option value="">-- Filter by Risk --</option>
        <option value="High">High</option>
        <option value="Medium">Medium</option>
        <option value="Low">Low</option>
        <option value="N/A">N/A</option>
      </select>

      <div id="defi-pools">Loading...</div>
    </div>
  </div>
</div>



  <script>

      function getRiskColor(risk) {
      if (!risk || risk === "N/A") return "gray";
      if (risk === "High") return "red";
      if (risk === "Medium") return "orange";
      if (risk === "Low") return "green";
      return "gray";
    }

    const getApyClass = apy => {
      if (apy >= 10) return "high";
      if (apy >= 5) return "medium";
      return "low";
    };

    async function loadData() {
      try {
        const res = await fetch("/api/pools");
        
        const data = await res.json();
        populateROIPools(data);

        const babylonContainer = document.getElementById("babylon-pools");
        const defiContainer = document.getElementById("defi-pools");
        const filterBox = document.getElementById("filter-box");
        const projectBox = document.getElementById("project-filter-box");
        const topContainer = document.getElementById("top-pools-list");
        const riskBox = document.getElementById("risk-filter-box");

        riskBox.addEventListener("change", () => {
          renderDefi(filterBox.value, projectBox.value, riskBox.value);
        });

        filterBox.addEventListener("change", () => {
          renderDefi(filterBox.value, projectBox.value, riskBox.value);
        });

        projectBox.addEventListener("change", () => {
          renderDefi(filterBox.value, projectBox.value, riskBox.value);
        });


        const babylonPools = data.filter(p => p.symbol === "BABY-BTC");
        const defiPools = data.filter(p => p.symbol !== "BABY-BTC");

        const topPools = [...defiPools].sort((a, b) => b.apy - a.apy).slice(0, 5);
        topContainer.innerHTML = topPools.map(pool => `
          <div class="pool">
            <div style="flex: 1;">
              <a href="/history/${encodeURIComponent(pool.symbol)}">${pool.symbol}</a>
              <span style="margin-left:8px; font-size: 0.85em; color: #888;">(${pool.project})</span>
            </div>
            <div>
              <span class="apy">${pool.apy.toFixed(2)}%</span>
              <span style="margin-left:10px; font-size: 0.85em; color: ${getRiskColor(pool.risk)};">Risk: ${pool.risk || "N/A"}</span>

            </div>
          </div>
        `).join("");


        babylonContainer.innerHTML = babylonPools.map(pool => `
          <div class="pool">
          <span>
            <a href="/history/${encodeURIComponent(pool.symbol)}">${pool.symbol}</a>
            <span style="margin-left:8px; font-size: 0.9em; color: gray;">(${"Babylon"})</span>
          </span>
          <span>
            <span class="apy">${pool.apy.toFixed(2)}%</span>
            <span style="margin-left:10px; font-size: 0.85em; color: green;">Risk: ${"Very Low"}</span>

            <span style="margin-left:10px; font-size: 0.85em; color: #888;">TVL: $${(pool.tvlUsd / 1e6).toFixed(2)}M</span>
          </span>
        </div>

        `).join("");

        const highestBySymbol = {};
        defiPools.forEach(p => {
          if (!highestBySymbol[p.symbol] || p.apy > highestBySymbol[p.symbol].apy) {
            highestBySymbol[p.symbol] = p;
          }
        });

        const finalDefi = Object.values(highestBySymbol).sort((a, b) => b.apy - a.apy);

        filterBox.innerHTML = `<option value="">-- Select a DeFi Pool --</option>`;
        finalDefi.forEach(pool => {
          const opt = document.createElement("option");
          opt.value = pool.symbol;
          opt.text = pool.symbol;
          filterBox.appendChild(opt);
        });

        const projects = [...new Set(finalDefi.map(p => p.project))].sort();
        projectBox.innerHTML = `<option value="">-- Filter by Project --</option>`;
        projects.forEach(project => {
          const opt = document.createElement("option");
          opt.value = project;
          opt.text = project;
          projectBox.appendChild(opt);
        });

      const renderDefi = (symbolFilter, projectFilter, riskFilter) => {
        defiContainer.innerHTML = "";
        finalDefi
          .filter(pool =>
            (!symbolFilter || pool.symbol === symbolFilter) &&
            (!projectFilter || pool.project === projectFilter) &&
            (!riskFilter || (pool.risk || "N/A") === riskFilter)
          )
          .forEach(pool => {
            defiContainer.innerHTML += `
            <div class="pool">
              <span>
                <a href="/history/${encodeURIComponent(pool.symbol)}">${pool.symbol}</a>
                <a href="/history/${encodeURIComponent(pool.symbol)}" style="margin-left:6px;">📊</a>
                <span style="margin-left:8px; font-size: 0.9em; color: gray;">(${pool.project})</span>
              </span>
              <span class="apy">${pool.apy.toFixed(2)}%</span>
              <span style="margin-left:10px; font-size: 0.85em; color: ${getRiskColor(pool.risk)};">Risk: ${pool.risk || "N/A"}</span>

            </div>`;

          });
      };


        renderDefi("", "");

        filterBox.addEventListener("change", () => {
          renderDefi(filterBox.value, projectBox.value);
        });

        projectBox.addEventListener("change", () => {
          renderDefi(filterBox.value, projectBox.value);
        });

      } catch (err) {
        console.error(err);
        document.getElementById("top-pools-list").innerText = "❌ Failed to load data.";
        document.getElementById("babylon-pools").innerText = "❌ Failed to load data.";
        document.getElementById("defi-pools").innerText = "❌ Failed to load data.";
      }
    }

    function populateROIPools(data) {
  const poolSelect = document.getElementById("roi-pool");
  poolSelect.innerHTML = "";
  data.forEach(p => {
    const opt = document.createElement("option");
    opt.value = p.apy;
    opt.text = `${p.symbol} (${p.apy.toFixed(2)}%)`;
    poolSelect.appendChild(opt);
  });
}

function calculateROI() {
  const amount = parseFloat(document.getElementById("roi-amount").value);
  const days = parseInt(document.getElementById("roi-days").value);
  const apy = parseFloat(document.getElementById("roi-pool").value);

  if (isNaN(amount) || isNaN(days) || isNaN(apy)) {
    document.getElementById("roi-result").textContent = "❌ Please fill in all fields.";
    return;
  }

  const dailyRate = apy / 100 / 365;
  const estimated = amount * Math.pow(1 + dailyRate, days);
  const earned = estimated - amount;

  document.getElementById("roi-result").textContent =
    `📈 After ${days} days, your $${amount.toFixed(2)} could become $${estimated.toFixed(2)} (+$${earned.toFixed(2)}).`;
}

    window.onload = loadData;
  </script>
</body>
</html>
"""

HISTORY_PAGE_SINGLE_NIGHTMODE = """<!DOCTYPE html>
<html lang="en">
<head>
    <title>APY History - {{ symbol }}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/luxon@3.4.3/build/global/luxon.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chartjs-adapter-luxon@1.3.1"></script>

    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Inter', sans-serif;
            padding: 20px;
            background: #f7931a; /* Bitcoin orange */
            color: #000;
        }
        .container {
            max-width: 800px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        }
        canvas {
            width: 100%;
            height: 400px;
        }
        .return-link {
            display: inline-block;
            margin-top: 20px;
            font-size: 0.9em;
            padding: 10px 16px;
            background: #4caf50;
            color: white;
            text-decoration: none;
            border-radius: 6px;
        }
        .meta-info p {
            margin: 4px 0;
            font-size: 0.95em;
        }
    </style>
</head>
<body>
    <div class="container">
        <h2>📈 APY History for {{ symbol }}</h2>

        <div class="meta-info">
            <p><strong>📦 Project:</strong> {{ project }}</p>
            <p><strong>🛡️ Risk:</strong> {{ risk }}</p>
            <p><strong>🔗 Chain:</strong> {{ chain }}</p>
            <p><strong>💰 TVL:</strong> ${{ '%.2f' % (tvl_usd / 1e6) }}M</p>
        </div>

        <canvas id="chart"></canvas>
        <a href="/" class="return-link">🔙 Back to main page</a>
    </div>
    <script>
        const data = {{ chart_data | safe }};
        const labels = data.map(d => d.timestamp);
        const apys = data.map(d => d.apy);
        new Chart(document.getElementById('chart'), {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: "{{ symbol }}",
                    data: apys,
                    borderWidth: 2,
                    borderColor: "#2e7d32",
                    backgroundColor: "rgba(46,125,50,0.2)",
                    fill: true,
                    tension: 0.3,
                    pointRadius: 3
                }]
            },
            options: {
              responsive: true,
              scales: {
                x: {
                  type: 'time',
                  time: {
                    tooltipFormat: 'MMM d, yyyy HH:mm',
                    displayFormats: {
                      hour: 'MMM d, HH:mm',
                      day: 'MMM d',
                      minute: 'HH:mm',
                    }
                  },
                  ticks: {
                    maxRotation: 30,
                    minRotation: 30
                  }
                },
                y: {
                  beginAtZero: true
                }
              },
              plugins: {
                legend: {
                  display: true
                },
                tooltip: {
                  mode: 'index',
                  intersect: false
                }
              }
            }

        });
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/pools")
def api_pools():
    try:
        conn = sqlite3.connect("data/btcfi.db")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("""
            SELECT symbol, project, apy, risk
            FROM pools p1
            WHERE timestamp = (
                SELECT MAX(timestamp) FROM pools p2 WHERE p2.symbol = p1.symbol
            )
        """)

        rows = cur.fetchall()
        result = [{
            "symbol": row["symbol"],
            "apy": row["apy"],
            "project": row["project"],
            "risk": row["risk"]
        } for row in rows]

        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/history/<symbol>")
def history_symbol(symbol):
    conn = sqlite3.connect("data/btcfi.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # Get APY history
    cur.execute("""
        SELECT timestamp, apy FROM pools
        WHERE symbol = ?
        ORDER BY timestamp DESC
        LIMIT 100
    """, (symbol,))
    rows = cur.fetchall()[::-1]
    data = [{"timestamp": row["timestamp"].replace(" ", "T")[:16], "apy": row["apy"]} for row in rows if row["apy"] is not None]

    # Get latest metadata (project, risk, tvl, etc.)
    cur.execute("""
        SELECT symbol, project, risk, chain, tvlUsd
        FROM pools
        WHERE symbol = ?
        ORDER BY timestamp DESC
        LIMIT 1
    """, (symbol,))
    meta = cur.fetchone()

    conn.close()
    return render_template_string(
        HISTORY_PAGE_SINGLE_NIGHTMODE,
        chart_data=json.dumps(data),
        symbol=symbol,
        project=meta["project"] if meta else "Unknown",
        risk=meta["risk"] if meta else "N/A",
        chain=meta["chain"] if meta else "N/A",
        tvl_usd=meta["tvlUsd"] if meta else 0,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
