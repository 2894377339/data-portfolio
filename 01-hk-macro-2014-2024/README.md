# 作品 01：香港宏觀經濟速覽 2014–2024

## 內容

- `analysis.py` — 由世界銀行 API 下載數據、清理、畫圖嘅完整程式，一鍵重跑
- `data/hk_macro_2014_2024.csv` — 11 年 × 3 個指標嘅原始數據
- `charts/` — 3 張圖：
  - `chart1_gdp_vs_inflation.png` — GDP 增長 vs 通脹走勢
  - `chart2_gdp_growth_bars.png` — 每年 GDP 增長（紅色 = 負增長）
  - `chart3_gdp_vs_unemployment.png` — GDP 增長 vs 失業率散佈圖
- `interpretation.md` — 中文解讀連數字一覽

## 點重跑

```bash
python3 analysis.py
```

需要 pandas、matplotlib、seaborn（呢部機已經有）。程式會重新由世界銀行 API 下載最新數據，圖表同 CSV 會自動覆蓋。

## 主要發現

1. 11 年平均增長 1.3%，剔除 2020 年有 2.1%；3 年負增長（2019、2020、2022）。
2. 失業率 2020 年見頂 5.8%，2024 年回落到 3.0%，接近疫情前。
3. 通脹 2021–2024 年穩定喺 1.6%–2.1%；2023–2024 年整體格局返到疫情前常態。
