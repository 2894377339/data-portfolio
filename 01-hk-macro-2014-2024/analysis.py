"""
香港宏觀經濟速覽 2014–2024 (Hong Kong Macro Snapshot 2014–2024)
資料來源: World Bank Open Data (https://data.worldbank.org),
          經 awesomedata/awesome-public-datasets「Economics」分類列出,
          API 免費, 無需登入或 API key.
下載日期: 2026-12-08. API 最後更新: 2026-11-11.
指標:
  NY.GDP.MKTP.KD.ZG  GDP growth (annual %)
  FP.CPI.TOTL.ZG     Inflation, consumer prices (annual %)
  SL.UEM.TOTL.ZS     Unemployment, total (% of total labor force)
"""
import json
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
CHART_DIR = BASE / "charts"
DATA_DIR.mkdir(exist_ok=True)
CHART_DIR.mkdir(exist_ok=True)

INDICATORS = {
    "gdp_growth": "NY.GDP.MKTP.KD.ZG",
    "inflation": "FP.CPI.TOTL.ZG",
    "unemployment": "SL.UEM.TOTL.ZS",
}
YEARS = "2014:2024"

def fetch(indicator: str) -> pd.DataFrame:
    url = (
        f"https://api.worldbank.org/v2/country/HKG/indicator/{indicator}"
        f"?format=json&date={YEARS}&per_page=100"
    )
    with urllib.request.urlopen(url, timeout=30) as resp:
        payload = json.load(resp)
    rows = [
        {"year": int(r["date"]), "value": r["value"]}
        for r in payload[1] if r["value"] is not None
    ]
    return pd.DataFrame(rows).sort_values("year").reset_index(drop=True)

frames = {}
for name, code in INDICATORS.items():
    df = fetch(code)
    frames[name] = df.set_index("year")["value"].rename(name)
    print(f"{name}: {len(df)} yearly observations, "
          f"{df['year'].min()}–{df['year'].max()}")

df = pd.concat(frames.values(), axis=1).reset_index()
df.to_csv(DATA_DIR / "hk_macro_2014_2024.csv", index=False)
print(df.to_string(index=False))

# ---- descriptive stats ----
print("\n--- summary ---")
print(df.describe().round(2).to_string())
corr = df["gdp_growth"].corr(df["unemployment"])
print(f"\nCorrelation (GDP growth vs unemployment): {corr:.2f}")
print(f"Mean GDP growth 2014-2024: {df['gdp_growth'].mean():.2f}%")
print(f"Mean GDP growth excl. 2020: "
      f"{df.loc[df['year'] != 2020, 'gdp_growth'].mean():.2f}%")
print(f"Worst year: {df.loc[df['gdp_growth'].idxmin(), 'year']} "
      f"({df['gdp_growth'].min():.1f}%)")
print(f"Best year: {df.loc[df['gdp_growth'].idxmax(), 'year']} "
      f"({df['gdp_growth'].max():.1f}%)")
print(f"Unemployment peak: {df.loc[df['unemployment'].idxmax(), 'year']} "
      f"({df['unemployment'].max():.1f}%)")
print(f"Inflation range: {df['inflation'].min():.1f}% – "
      f"{df['inflation'].max():.1f}%")

# ---- charts ----
sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 150

# Chart 1: GDP growth vs inflation, 2014-2024
fig, ax1 = plt.subplots(figsize=(10, 5))
ax1.axvspan(2019.5, 2020.5, color="grey", alpha=0.15, label="COVID-19 (2020)")
ax1.plot(df["year"], df["gdp_growth"], marker="o", color="#1f77b4",
         label="GDP growth (%)")
ax1.plot(df["year"], df["inflation"], marker="s", color="#d62728",
         label="Inflation, CPI (%)")
ax1.axhline(0, color="black", linewidth=0.8)
ax1.set_xlabel("Year")
ax1.set_ylabel("Annual %")
ax1.set_title("Hong Kong: GDP Growth vs Inflation, 2014–2024")
ax1.set_xticks(df["year"])
ax1.legend(loc="lower left")
fig.tight_layout()
fig.savefig(CHART_DIR / "chart1_gdp_vs_inflation.png")
plt.close(fig)

# Chart 2: GDP growth bars, negative years highlighted
fig, ax = plt.subplots(figsize=(10, 5))
colors = ["#d62728" if v < 0 else "#1f77b4" for v in df["gdp_growth"]]
ax.bar(df["year"], df["gdp_growth"], color=colors)
ax.axhline(0, color="black", linewidth=0.8)
for x, v in zip(df["year"], df["gdp_growth"]):
    ax.text(x, v + (0.35 if v >= 0 else -0.55), f"{v:.1f}",
            ha="center", fontsize=9)
ax.set_xlabel("Year")
ax.set_ylabel("GDP growth (annual %)")
ax.set_title("Hong Kong GDP Growth by Year, 2014–2024 (red = contraction)")
ax.set_xticks(df["year"])
fig.tight_layout()
fig.savefig(CHART_DIR / "chart2_gdp_growth_bars.png")
plt.close(fig)

# Chart 3: GDP growth vs unemployment (Okun-style scatter)
fig, ax = plt.subplots(figsize=(8, 5))
sns.regplot(data=df, x="gdp_growth", y="unemployment", ax=ax,
            scatter_kws={"s": 60}, line_kws={"color": "#d62728"})
for _, r in df.iterrows():
    ax.annotate(int(r["year"]), (r["gdp_growth"], r["unemployment"]),
                textcoords="offset points", xytext=(5, 5), fontsize=9)
ax.set_xlabel("GDP growth (annual %)")
ax.set_ylabel("Unemployment (% of labour force)")
ax.set_title(f"Hong Kong: GDP Growth vs Unemployment, 2014–2024\n"
             f"Correlation r = {corr:.2f}")
fig.tight_layout()
fig.savefig(CHART_DIR / "chart3_gdp_vs_unemployment.png")
plt.close(fig)

print("\nCharts saved to", CHART_DIR)
