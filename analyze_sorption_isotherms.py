# -*- coding: utf-8 -*-
"""
咖啡水分吸附等溫線 (MSI) 分析 —— 2025 版資料集
================================================
資料來源：Collazos-Escobar, Bahamón-Monje & Gutiérrez-Guzmán (2025)
          Data in Brief 61:111738 · DOI 10.1016/j.dib.2025.111738
          Mendeley Data 10.17632/p39cd74rwv.2
          · WorkingSorptionIsotherms.xlsx      （2637 筆，DDI 法）
          · InitialCharacterizationCoffee.xlsx （81 筆，同批樣品的水分 + aw）

資料結構（依論文 Data Description）：
  Samples      = 咖啡樣品編號（論文未直接標示型態，本腳本依初始特性含水量推定，見 TYPE_MAP）
  Replicates   = 重複編號 1–3
  Type         = 吸附過程：1 = 脫附 Desorption、2 = 吸附 Adsorption
  Temperature  = 25 / 35 / 45 °C
  Water activity, EMC (% d.b.), EMC (% w.b.)

⚠ 這是與 FT-NIR 教材「不同論文、不同樣品」的資料集，不可逐樣品配對。

輸出 msi_data.json，供教學網頁第 2 章使用。
"""
import glob, json, os
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

R_GAS = 8.314
DATA_DIR = glob.glob('Dataset_Collazos*')[0]
SRC = "Collazos-Escobar et al. (2025) Data in Brief 61:111738"

# Samples → 咖啡型態：論文未明確對應，依初始特性表的平均含水量推定
# （Sample 2 差 0.06、Sample 3 差 0.08 %d.b.，吻合度極高；Sample 1 差 0.46）
TYPE_MAP = {1: ("帶殼外殼", "Parchment husk", "#d97706"),
            2: ("帶殼豆", "Parchment coffee", "#dc2626"),
            3: ("生豆", "Green coffee", "#1d4ed8")}
ZONE_MAP = {1: ("脫附（乾燥）", "Desorption"), 2: ("吸附（回潮）", "Adsorption")}

iso = pd.read_excel(os.path.join(DATA_DIR, 'WorkingSorptionIsotherms.xlsx'), sheet_name=0)
iso.columns = [str(c).strip() for c in iso.columns]
DB = [c for c in iso.columns if 'd.b' in c][0]
WB = [c for c in iso.columns if 'w.b' in c][0]
AW, TT = 'Water activity', 'Temperature (°C)'

char = pd.read_excel(os.path.join(DATA_DIR, 'InitialCharacterizationCoffee.xlsx'), sheet_name=0)
char.columns = [str(c).strip() for c in char.columns]
char['Type'] = char['Type'].ffill().str.strip()
CM = [c for c in char.columns if 'Moisture' in c][0]
CA = [c for c in char.columns if 'Water activity' in c][0]
char['db'] = 100 * char[CM] / (100 - char[CM])

to_wb = lambda db: 100 * db / (100 + db)


def gab(aw, m0, C, K):
    """GAB 三參數模型。m0 = 單分子層含水量（乾基 %）。"""
    return m0 * C * K * aw / ((1 - K * aw) * (1 - K * aw + C * K * aw))


def fit_gab(aw, m):
    best = None
    for p0 in ([8, 20, 0.8], [10, 100, 0.5], [6, 10, 0.9], [12, 300, 0.3]):
        try:
            p, cov = curve_fit(gab, aw, m, p0=p0, maxfev=100000,
                               bounds=([0.1, 0.1, 0.05], [40, 5000, 1.02]))
            r2 = 1 - ((m - gab(aw, *p)) ** 2).sum() / ((m - m.mean()) ** 2).sum()
            if best is None or r2 > best[2]:
                best = (p, cov, r2)
        except Exception:
            pass
    p, cov, r2 = best
    return p, float(np.sqrt(np.diag(cov))[0]), r2


# ---------------------------------------------------------------- 1. GAB 擬合
# GAB 需要完整的 S 型曲線才穩定。單看脫附段（aw 0.09–0.68）會讓 m₀ 外推到
# 資料範圍之外、且隨溫度上升而「增加」（物理上錯誤）。因此改以論文定義的
# 「工作等溫線」＝脫附＋吸附合併（aw 0.09–0.90）擬合。
# 代價：兩支曲線間存在遲滯，合併擬合會犧牲一些 R²，此點如實報告。
fits = []
for (samp, T), g in iso.groupby(['Samples', TT]):
    o = np.argsort(g[AW].to_numpy(float))
    aw, m = g[AW].to_numpy(float)[o], g[DB].to_numpy(float)[o]
    p, se, r2 = fit_gab(aw, m)
    zh, en = TYPE_MAP[samp][:2]
    fits.append({"sample": int(samp), "type_zh": zh, "type_en": en,
                 "zone": "Working", "zone_zh": "工作等溫線（脫附＋吸附）", "T": int(T),
                 "n": int(len(aw)), "m_db_max": round(float(m.max()), 2),
                 "m0_db": round(float(p[0]), 2), "m0_wb": round(to_wb(float(p[0])), 2),
                 "m0_wb_lo": round(to_wb(float(p[0] - 1.96 * se)), 2),
                 "m0_wb_hi": round(to_wb(float(p[0] + 1.96 * se)), 2),
                 "C": round(float(p[1]), 1), "K": round(float(p[2]), 3),
                 "r2": round(float(r2), 4),
                 "aw_min": round(float(aw.min()), 3), "aw_max": round(float(aw.max()), 3)})

# ---------------------------------------------------------------- 2. 等溫線曲線（畫圖）
curves = []
for samp in sorted(TYPE_MAP):
    zh, en, color = TYPE_MAP[samp]
    for zone in (1, 2):
        g = iso[(iso.Samples == samp) & (iso.Type == zone) & (iso[TT] == 25)]
        if not len(g):
            continue
        o = np.argsort(g[AW].to_numpy(float))
        f = next(x for x in fits if x['sample'] == samp and x['T'] == 25)
        grid = np.linspace(g[AW].min(), g[AW].max(), 60)
        curves.append({
            "label": f"{zh}·{ZONE_MAP[zone][0]}", "sample": samp, "zone": ZONE_MAP[zone][1],
            "color": color, "dashed": zone == 2,
            "points": [{"x": round(float(a), 4), "y": round(float(v), 3)}
                       for a, v in zip(g[AW].to_numpy(float)[o], g[WB].to_numpy(float)[o])][::3],
            "fit": [{"x": round(float(a), 4), "y": round(to_wb(float(gab(a, f['m0_db'], f['C'], f['K']))), 3)}
                    for a in grid],
            "m0_wb": f['m0_wb']})

# ---------------------------------------------------------------- 3. 等量吸附熱 q_st
def aw_at(samp, T, m_db):
    g = iso[(iso.Samples == samp) & (iso.Type == 1) & (iso[TT] == T)]
    m, a = g[DB].to_numpy(float), g[AW].to_numpy(float)
    o = np.argsort(m)
    return float(np.interp(m_db, m[o], a[o])) if m.min() <= m_db <= m.max() else None


qst, overlap = [], []
for samp in sorted(TYPE_MAP):
    zh = TYPE_MAP[samp][0]
    rngs = []
    for T in (25, 35, 45):
        g = iso[(iso.Samples == samp) & (iso.Type == 1) & (iso[TT] == T)]
        rngs.append((T, float(g[DB].min()), float(g[DB].max())))
    lo, hi = max(r[1] for r in rngs), min(r[2] for r in rngs)
    overlap.append({"sample": samp, "type_zh": zh,
                    "ranges": [{"T": t, "lo": round(a, 2), "hi": round(b, 2)} for t, a, b in rngs],
                    "common_lo": round(lo, 2), "common_hi": round(hi, 2),
                    "common_span": round(hi - lo, 2)})
    series = []
    for m_db in np.arange(np.ceil(lo * 2) / 2, hi + 1e-9, 0.5):
        pts = [(1 / (T + 273.15), np.log(a)) for T in (25, 35, 45)
               if (a := aw_at(samp, T, m_db)) is not None]
        if len(pts) == 3:
            x = np.array([p[0] for p in pts]); yv = np.array([p[1] for p in pts])
            xm = x.mean()
            b = float(((x - xm) * (yv - yv.mean())).sum() / ((x - xm) ** 2).sum())
            resid = yv - (yv.mean() + b * (x - xm))
            sy = float(np.sqrt((resid ** 2).sum() / 1))
            se_b = sy / float(np.sqrt(((x - xm) ** 2).sum()))
            series.append({"m_db": round(float(m_db), 2), "m_wb": round(to_wb(float(m_db)), 2),
                           "qst": round(-b * R_GAS / 1000, 1), "se": round(se_b * R_GAS / 1000, 1)})
    # 趨勢是否可解析：點數足夠、且 q_st 與含水量呈明確單調下降
    ok = False; rho = None
    if len(series) >= 5:
        x = np.array([p['m_db'] for p in series]); yv = np.array([p['qst'] for p in series])
        rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(yv))
        rho = float(np.corrcoef(rx, ry)[0, 1])
        ok = rho <= -0.7
    qst.append({"sample": samp, "type_zh": zh, "color": TYPE_MAP[samp][2],
                "series": series, "n_pts": len(series),
                "rho": None if rho is None else round(rho, 2), "resolvable": ok})

# ---------------------------------------------------------------- 4. 遲滯
hysteresis = []
for samp in sorted(TYPE_MAP):
    des = iso[(iso.Samples == samp) & (iso.Type == 1) & (iso[TT] == 25)]
    ads = iso[(iso.Samples == samp) & (iso.Type == 2) & (iso[TT] == 25)]
    lo = max(des[AW].min(), ads[AW].min()); hi = min(des[AW].max(), ads[AW].max())
    rows = []
    for a in np.round(np.arange(np.ceil(lo * 100) / 100, hi + 1e-9, 0.02), 2):
        f = lambda g: float(np.interp(a, g[AW].to_numpy(float)[np.argsort(g[AW])],
                                      g[WB].to_numpy(float)[np.argsort(g[AW])]))
        rows.append({"aw": float(a), "des": round(f(des), 2), "ads": round(f(ads), 2),
                     "diff": round(f(des) - f(ads), 2)})
    span = float(hi - lo)
    hysteresis.append({"sample": samp, "type_zh": TYPE_MAP[samp][0],
                       "aw_lo": round(float(lo), 3), "aw_hi": round(float(hi), 3),
                       "aw_span": round(span, 3), "rows": rows,
                       "assessable": bool(span >= 0.15),
                       "mean_diff": round(float(np.mean([r['diff'] for r in rows])), 2) if rows else None})

# ---------------------------------------------------------------- 5. 同批樣品 水分 vs aw
same = []
for t, g in char.groupby('Type'):
    same.append({"type_en": t, "n": int(len(g)),
                 "wb_mean": round(float(g[CM].mean()), 2), "wb_sd": round(float(g[CM].std()), 2),
                 "db_mean": round(float(g['db'].mean()), 2),
                 "aw_mean": round(float(g[CA].mean()), 3), "aw_sd": round(float(g[CA].std()), 3),
                 "aw_min": round(float(g[CA].min()), 3), "aw_max": round(float(g[CA].max()), 3)})
same.sort(key=lambda r: r['wb_mean'])
spread_wb = round(max(r['wb_mean'] for r in same) - min(r['wb_mean'] for r in same), 2)
aw_lo = min(r['aw_mean'] for r in same); aw_hi = max(r['aw_mean'] for r in same)

# ---------------------------------------------------------------- 6. 輸出
des = [f for f in fits]
allq = [p for s in qst for p in s['series']]
out = {
    "source": SRC, "doi": "10.1016/j.dib.2025.111738", "data_doi": "10.17632/p39cd74rwv.2",
    "n_rows": int(len(iso)), "n_char": int(len(char)),
    "note": "與 FT-NIR 教材為不同論文、不同樣品，不可逐樣品配對；Samples→咖啡型態為依含水量推定",
    "fits": fits, "curves": curves, "qst": qst, "overlap": overlap,
    "hysteresis": hysteresis, "same_sample": same,
    "summary": {
        "aw_min": round(float(iso[AW].min()), 3), "aw_max": round(float(iso[AW].max()), 3),
        "wb_min": round(float(iso[WB].min()), 2), "wb_max": round(float(iso[WB].max()), 2),
        "temps": [25, 35, 45], "n_types": len(TYPE_MAP),
        "m0_min": round(min(f['m0_wb'] for f in des), 2),
        "m0_max": round(max(f['m0_wb'] for f in des), 2),
        "overlap_min": round(min(o['common_span'] for o in overlap), 1),
        "overlap_max": round(max(o['common_span'] for o in overlap), 1),
        "qst_min": min(p['qst'] for p in allq), "qst_max": max(p['qst'] for p in allq),
        "qst_se_max": max(p['se'] for p in allq),
        "hyst_mean": round(float(np.mean([h['mean_diff'] for h in hysteresis if h['mean_diff']])), 2),
        "same_spread_wb": spread_wb, "same_aw_lo": round(aw_lo, 3), "same_aw_hi": round(aw_hi, 3),
    },
}
json.dump(out, open('msi_data.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ---------------------------------------------------------------- 主控台
S = out['summary']
print("=" * 76)
print(f"資料：{SRC}")
print(f"  等溫線 {out['n_rows']} 筆；aw {S['aw_min']}–{S['aw_max']}；"
      f"含水量 {S['wb_min']}–{S['wb_max']} %w.b.；溫度 {S['temps']} °C；{S['n_types']} 種咖啡型態")
print(f"  初始特性 {out['n_char']} 筆（同批樣品同時測水分與 aw）")
print(f"  ⚠ {out['note']}")
print("-" * 76)
print("GAB 擬合（工作等溫線＝脫附＋吸附合併，aw 0.09–0.90）")
print(f"  {'型態':<8}{'T':>4}{'m₀(%w.b.)':>11}{'95% CI':>16}{'R²':>9}")
for f in sorted(des, key=lambda x: (x['sample'], x['T'])):
    print(f"  {f['type_zh']:<8}{f['T']:>4}{f['m0_wb']:>11.2f}"
          f"{f'{f['m0_wb_lo']:.2f}–{f['m0_wb_hi']:.2f}':>16}{f['r2']:>9.4f}")
print("-" * 76)
print("淨等量吸附熱 q_st（Clausius-Clapeyron，三個溫度；僅用脫附段）")
for o in overlap:
    print(f"  {o['type_zh']}：共同區間 {o['common_lo']}–{o['common_hi']} %d.b."
          f"（{o['common_span']} 個百分點）")
for s in qst:
    if len(s['series']) >= 2:
        a, b = s['series'][0], s['series'][-1]
        tag = '✅ 趨勢可解析' if s['resolvable'] else '⚠ 趨勢不穩定'
        print(f"  {s['type_zh']}：{a['m_wb']}→{b['m_wb']} %w.b. 時 q_st {a['qst']}→{b['qst']} kJ/mol"
              f"（{s['n_pts']} 點，單調性 ρ={s['rho']}）{tag}")
print(f"  q_st 範圍 {S['qst_min']}–{S['qst_max']} kJ/mol（純水汽化潛熱約 43.9）")
print("-" * 76)
print("遲滯 (Hysteresis)：同一 aw 下脫附與吸附的含水量差")
for h in hysteresis:
    if h['assessable']:
        print(f"  {h['type_zh']}：aw {h['aw_lo']}–{h['aw_hi']}（寬 {h['aw_span']}），平均遲滯 {h['mean_diff']:+.2f} 個百分點")
    else:
        print(f"  {h['type_zh']}：脫附與吸附僅在 aw {h['aw_lo']}–{h['aw_hi']} 交會（寬 {h['aw_span']}）→ ⚠ 重疊過窄，無法評估遲滯")
print("  說明：DDI 工作等溫線的設計是脫附 0.6→0.1、吸附 0.6→0.9，兩支曲線本來就只在起點附近交會，")
print("        因此這份資料（與 2024 版一樣）不適合用來量化遲滯。要測遲滯需另行設計重疊的實驗。")
print("-" * 76)
print("同批樣品的水分 vs aw（InitialCharacterizationCoffee）")
print(f"  {'型態':<20}{'n':>4}{'水分%w.b.':>12}{'aw':>16}")
for r in same:
    print(f"  {r['type_en']:<20}{r['n']:>4}{r['wb_mean']:>8.2f}±{r['wb_sd']:<4.2f}"
          f"{r['aw_mean']:>10.3f}±{r['aw_sd']:<5.3f}")
print(f"  → aw 幾乎相同（{S['same_aw_lo']}–{S['same_aw_hi']}），含水量卻相差 "
      f"{S['same_spread_wb']} 個百分點：同一 aw 不等於同一水分")
print("=" * 76)
print(f"[OK] msi_data.json 已輸出（{len(json.dumps(out))} bytes）")
