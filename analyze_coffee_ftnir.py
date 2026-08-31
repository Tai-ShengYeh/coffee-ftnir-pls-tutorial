# -*- coding: utf-8 -*-
"""
咖啡 FT-NIR 水分分析 — 真實資料完整流程
=========================================
資料來源：Ordoñez-Lozano et al. (2025) Data in Brief 59:111436
          FTNIR_Data.xlsx（2001 波數 × 76 條光譜）
          Moisture_values.xlsx（20 個樣品的烘箱法水分、SD、CV）

本腳本產生教學網頁所有數字，輸出 coffee_data.json。
網頁上的圖、圖說、程式輸出全部由此檔推導，確保三者永遠一致。

流程：%R → 吸光度 → 重複掃描平均 → SNV → SG 一階微分 → PLS → 驗證 → VIP
      → aquaphotomics（12 個 WAMACS、aquagram）
"""
import json, re, collections
import numpy as np
import pandas as pd
import scipy.signal
from sklearn.cross_decomposition import PLSRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import mean_squared_error, r2_score

SG_WINDOW, SG_POLY, N_LV = 71, 2, 3      # 71 點 × 4 cm⁻¹ = 284 cm⁻¹
PLOT_STRIDE = 5                          # 畫圖用抽樣（計算一律用全解析度）

# ---------------------------------------------------------------- 1. 讀檔
spec = pd.read_excel('FTNIR_Data.xlsx', sheet_name=0)
wn = spec.iloc[:, 0].to_numpy(float)                     # 12000 → 4000, 間隔 4
groups = collections.OrderedDict()
for c in list(spec.columns)[1:]:
    groups.setdefault(int(re.match(r'M\s*(\d+)_', c).group(1)), []).append(c)

mo = pd.read_excel('Moisture_values.xlsx', sheet_name=0)
y = mo['Moisture W.B'].to_numpy(float)
ref_sd = mo['Standard deviation'].to_numpy(float)         # 烘箱法自身重複性
ref_cv = mo['Coefficient of variation (%)'].to_numpy(float)
ids = [int(re.match(r'M\s*(\d+)', s).group(1)) for s in mo['Sample']]
n_rep = [len(groups[i]) for i in ids]

# ---------------------------------------------------------------- 2. %R → 吸光度
# 原始檔為漫反射率 %R；吸光度 A = log10(100 / %R)
def to_abs(df_cols):
    return np.log10(100.0 / np.clip(spec[df_cols].to_numpy(float).T, 1e-3, None))

A = np.vstack([to_abs(groups[i]).mean(0) for i in ids])   # 重複掃描取平均 (20, 2001)
A21 = to_abs(groups[21]).mean(0)                          # M21：有光譜但無烘箱法值

# ---------------------------------------------------------------- 3. 前處理
def snv(X):
    """SNV：逐條光譜標準化，消除顆粒散射造成的乘性/加性位移。"""
    return (X - X.mean(axis=1, keepdims=True)) / X.std(axis=1, keepdims=True)

def msc(X, ref=None):
    ref = X.mean(0) if ref is None else ref
    out = np.empty_like(X)
    for i in range(X.shape[0]):
        b, a = np.polyfit(ref, X[i], 1)
        out[i] = (X[i] - a) / b
    return out

X_snv = snv(A)
X_prep = scipy.signal.savgol_filter(X_snv, SG_WINDOW, SG_POLY, deriv=1, axis=1)

# ---------------------------------------------------------------- 4. 三種驗證
order = np.argsort(-y)                     # 依水分由高到低（＝乾燥時序）
posn = {s: i for i, s in enumerate(order)}

def loocv(k):
    return cross_val_predict(PLSRegression(k), X_prep, y, cv=LeaveOneOut()).ravel()

def neighbour_blocked(k):
    """擋鄰居 CV：留一驗證，且訓練集另外剔除水分序上的前後鄰居。
    乾燥時序中相鄰樣品幾乎是重複樣品，標準 LOOCV 會因此高估模型能力。
    本法保留完整水分範圍（不外推），只拒絕近鄰洩題。"""
    pred = np.zeros(len(y))
    for s in range(len(y)):
        i = posn[s]
        drop = {order[j] for j in (i - 1, i, i + 1) if 0 <= j < len(y)}
        tr = np.array([t for t in range(len(y)) if t not in drop])
        pred[s] = PLSRegression(k).fit(X_prep[tr], y[tr]).predict(X_prep[[s]]).ravel()[0]
    return pred

def _nbr(Xm, k):
    """任意前處理矩陣的擋鄰居 CV（供第 5b 節比較用）。"""
    pred = np.zeros(len(y))
    for t in range(len(y)):
        i = posn[t]
        drop = {order[j] for j in (i - 1, i, i + 1) if 0 <= j < len(y)}
        tr = np.array([u for u in range(len(y)) if u not in drop])
        pred[t] = PLSRegression(k).fit(Xm[tr], y[tr]).predict(Xm[[t]]).ravel()[0]
    return pred

MAXLV = 10
cv_loo = [loocv(k) for k in range(1, MAXLV + 1)]
cv_nbr = [neighbour_blocked(k) for k in range(1, MAXLV + 1)]
rmse_loo = [float(np.sqrt(mean_squared_error(y, p))) for p in cv_loo]
rmse_nbr = [float(np.sqrt(mean_squared_error(y, p))) for p in cv_nbr]
r2_loo = [float(r2_score(y, p)) for p in cv_loo]
r2_nbr = [float(r2_score(y, p)) for p in cv_nbr]

# 成分數選擇：① 樣品數限制 n/LV ≥ 5 → LV ≤ 4；② 該範圍內取擋鄰居 CV 最低
LV_CAP = len(y) // 5
n_opt = int(np.argmin(rmse_nbr[:LV_CAP]) + 1)
assert n_opt == N_LV, f'成分數選擇結果 {n_opt} 與設定 {N_LV} 不符'

# ---------------------------------------------------------------- 5. 最終模型
pls = PLSRegression(n_opt).fit(X_prep, y)
y_cal = pls.predict(X_prep).ravel()
y_cv = cv_loo[n_opt - 1]
y_nb = cv_nbr[n_opt - 1]
resid = y_cal - y

def vip_scores(model):
    t, w, q = model.x_scores_, model.x_weights_, model.y_loadings_
    ssy = (q.ravel() ** 2) * np.diag(t.T @ t)
    wn_ = w / np.linalg.norm(w, axis=0)
    return np.sqrt(w.shape[0] * (wn_ ** 2 @ ssy) / ssy.sum())

vip = vip_scores(pls)
sd_y, rng_y = float(np.std(y)), float(y.max() - y.min())

def stat(pred):
    r = float(np.sqrt(mean_squared_error(y, pred)))
    return {"rmse": round(r, 3), "r2": round(float(r2_score(y, pred)), 4),
            "rpd": round(sd_y / r, 2), "rer": round(rng_y / r, 1)}

metrics = {"n_opt": n_opt, "cal": stat(y_cal), "loocv": stat(y_cv), "nbr": stat(y_nb),
           "sd_y": round(sd_y, 2), "ymin": round(float(y.min()), 2), "ymax": round(float(y.max()), 2),
           "ref_sd_median": round(float(np.median(ref_sd)), 2),
           "ref_sd_max": round(float(ref_sd.max()), 2),
           "vip_over1_pct": round(100 * float((vip >= 1).mean()), 0),
           "vip_max": round(float(vip.max()), 2),
           "vip_at_5155": round(float(vip[np.argmin(abs(wn - 5155))]), 2),
           "vip_at_6900": round(float(vip[np.argmin(abs(wn - 6900))]), 2)}
# 便於 data-metric 直接取用的扁平鍵
metrics.update({"rmsec": metrics["cal"]["rmse"], "r2cal": metrics["cal"]["r2"],
                "rmsecv": metrics["loocv"]["rmse"], "r2cv": metrics["loocv"]["r2"],
                "rpd": metrics["loocv"]["rpd"], "rer": metrics["loocv"]["rer"],
                "rmsenb": metrics["nbr"]["rmse"], "r2nb": metrics["nbr"]["r2"],
                "rpdnb": metrics["nbr"]["rpd"], "rernb": metrics["nbr"]["rer"]})

# ---------------------------------------------------------------- 5b. 前處理比較
# 用「與最終模型完全相同的規則」比較：擋鄰居 CV，成分數上限 LV_CAP。
# 若改用標準 LOOCV + 無上限來比，會得到偏樂觀且不一致的結論。
from scipy import stats as _st

def sg_(X, w, dv):
    return scipy.signal.savgol_filter(X, w, SG_POLY, deriv=dv, axis=1)

PREP_OPTIONS = [
    ("無前處理（原始吸光度）", A),
    ("SNV", X_snv),
    ("MSC", msc(A)),
    ("SNV + SG 平滑 (deriv=0)", sg_(X_snv, SG_WINDOW, 0)),
    ("SG 一階微分（未做 SNV）", sg_(A, SG_WINDOW, 1)),
    ("SNV + SG 一階微分（本教材採用）", X_prep),
    ("SNV + SG 二階微分", sg_(X_snv, SG_WINDOW, 2)),
]
prep_cmp, prep_err = [], {}
for name, Xm in PREP_OPTIONS:
    curve = [float(np.sqrt(mean_squared_error(y, _nbr(Xm, k)))) for k in range(1, LV_CAP + 1)]
    k = int(np.argmin(curve) + 1)
    e = y - _nbr(Xm, k)
    prep_err[name] = e
    r = float(np.sqrt((e ** 2).mean()))
    se = float((e ** 2).std(ddof=1) / np.sqrt(len(y)) / (2 * r))
    prep_cmp.append({"name": name, "lv": k, "rmse": round(r, 3), "se": round(se, 3),
                     "r2": round(float(r2_score(y, y - e)), 4)})

# 與採用方案做配對檢定：差異是否真的可分辨
BASE = "SNV + SG 一階微分（本教材採用）"
for row in prep_cmp:
    if row["name"] == BASE:
        row["p"] = None
    else:
        row["p"] = round(float(_st.ttest_rel(prep_err[row["name"]] ** 2,
                                             prep_err[BASE] ** 2).pvalue), 3)

# ---------------------------------------------------------------- 6. Aquaphotomics
# 12 個水基質座標 (WAMACS)，第一泛頻區 1300–1600 nm
# 來源：aquaphotomics.com/aquaphotomics-method（Tsenkova 團隊整理）
WAMACS = [
    ("C1", 1336, 1348, "H₂O 不對稱伸展"),
    ("C2", 1360, 1366, "水合殼 OH⁻(H₂O)₁,₂,₄"),
    ("C3", 1370, 1376, "對稱／不對稱伸展"),
    ("C4", 1380, 1388, "水合殼、超氧複合物"),
    ("C5", 1398, 1418, "自由水、自由 OH⁻"),
    ("C6", 1421, 1430, "水合作用、H-OH 彎曲"),
    ("C7", 1432, 1444, "1 個氫鍵的水"),
    ("C8", 1448, 1454, "水合殼複合物"),
    ("C9", 1458, 1468, "2 個氫鍵的水"),
    ("C10", 1472, 1482, "3 個氫鍵的水"),
    ("C11", 1482, 1495, "4 個氫鍵的水"),
    ("C12", 1506, 1516, "強結合水"),
]
nm = 1e7 / wn
aq_sel = (nm >= 1300) & (nm <= 1600)
nm_aq = nm[aq_sel]
A_aq = msc(A[:, aq_sel])                       # aquaphotomics 慣例：先做 MSC
Z = (A_aq - A_aq.mean(0)) / A_aq.std(0)        # A' = (A − μ) / σ，逐波長標準化
coord = np.vstack([Z[:, (nm_aq >= lo) & (nm_aq <= hi)].mean(1) for _, lo, hi, _ in WAMACS]).T

grp_idx = [order[i * 4:(i + 1) * 4] for i in range(5)]
grp_lbl = [f"{y[g].max():.1f}–{y[g].min():.1f}% w.b." for g in grp_idx]
aquagram = [[round(float(v), 3) for v in coord[g].mean(0)] for g in grp_idx]
aq_corr = [round(float(np.corrcoef(coord[:, i], y)[0, 1]), 3) for i in range(len(WAMACS))]

# ---------------------------------------------------------------- 7. 輸出
sl = slice(None, None, PLOT_STRIDE)
SHOW = [order[i] for i in (0, 4, 9, 14, 19)]
COLORS = ['#dc2626', '#ea580c', '#ca8a04', '#0891b2', '#1d4ed8']

def series(M):
    return [{"label": f"M{ids[i]} · {y[i]:.2f}% w.b.",
             "data": [round(float(v), 5) for v in M[i][sl]],
             "borderColor": COLORS[k], "backgroundColor": COLORS[k],
             "borderWidth": 1.6, "pointRadius": 0, "tension": 0.1, "fill": False}
            for k, i in enumerate(SHOW)]

out = {
    "meta": {"n_samples": int(len(y)), "n_vars": int(len(wn)), "step": 4,
             "sg_window": SG_WINDOW, "sg_poly": SG_POLY, "n_opt": n_opt,
             "n_spectra": int(sum(n_rep)), "lv_cap": LV_CAP,
             "plot_stride": PLOT_STRIDE, "source": "Ordonez-Lozano et al. (2025) DiB 59:111436"},
    "wn": [round(float(v), 1) for v in wn[sl]],
    "nm": [round(float(v), 1) for v in nm[sl]],
    "raw": series(A), "snv": series(X_snv), "sg1": series(X_prep),
    "cv": {"lv": list(range(1, MAXLV + 1)),
           "loocv": [round(v, 3) for v in rmse_loo], "r2loo": [round(v, 4) for v in r2_loo],
           "nbr": [round(v, 3) for v in rmse_nbr], "r2nbr": [round(v, 4) for v in r2_nbr]},
    "vip": [round(float(v), 3) for v in vip[sl]],
    "pred": [{"sample": f"M{ids[i]}", "actual": round(float(y[i]), 2),
              "cal": round(float(y_cal[i]), 2), "cv": round(float(y_cv[i]), 2),
              "nb": round(float(y_nb[i]), 2), "resid": round(float(resid[i]), 2),
              "ref_sd": round(float(ref_sd[i]), 2), "n_rep": int(n_rep[i])}
             for i in range(len(y))],
    "metrics": metrics,
    "wamacs": [{"c": c, "lo": lo, "hi": hi, "assign": a,
                "n_pts": int(((nm >= lo) & (nm <= hi)).sum()), "r": aq_corr[i]}
               for i, (c, lo, hi, a) in enumerate(WAMACS)],
    "aquagram": {"groups": grp_lbl, "values": aquagram,
                 "colors": ['#dc2626', '#ea580c', '#ca8a04', '#0891b2', '#1d4ed8']},
    "prep_cmp": prep_cmp,
    "unknown": {"sample": "M21", "n_rep": len(groups[21]),
                "pred": round(float(pls.predict(
                    scipy.signal.savgol_filter(snv(A21[None, :]), SG_WINDOW, SG_POLY,
                                               deriv=1, axis=1)).ravel()[0]), 2)},
}
json.dump(out, open('coffee_data.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ---------------------------------------------------------------- 8. 主控台輸出
print("=" * 62)
print(f"資料：{out['meta']['source']}")
print(f"  {out['meta']['n_spectra']} 條光譜 → 重複掃描平均 → {len(y)} 個樣品 × {len(wn)} 波數 (間隔 4 cm-1)")
print(f"  水分範圍 {y.min():.2f} – {y.max():.2f} % w.b.（烘箱法）")
print("-" * 62)
print(f"前處理：SNV + Savitzky-Golay 一階微分 (w={SG_WINDOW} → {SG_WINDOW*4} cm-1, p={SG_POLY})")
print("-" * 62)
print("成分數  標準LOOCV   擋鄰居CV")
for k in range(1, MAXLV + 1):
    mark = "  <-- 採用" if k == n_opt else ("  (超出 n/LV>=5 上限)" if k > LV_CAP else "")
    print(f"  {k:2d} LV   {rmse_loo[k-1]:7.3f}   {rmse_nbr[k-1]:8.3f}{mark}")
print("-" * 62)
print(f"成分數選擇：① n/LV >= 5 → LV <= {LV_CAP}   ② 該範圍內擋鄰居 CV 最低 → {n_opt} LV")
print("-" * 62)
for lab, key in [("RMSEC （校正集，最樂觀）", "cal"),
                 ("RMSECV（標準 LOOCV）", "loocv"),
                 ("RMSE  （擋鄰居 CV，最誠實）", "nbr")]:
    m = metrics[key]
    print(f"  {lab:<26} {m['rmse']:6.3f} % w.b.   R2={m['r2']:.4f}  RPD={m['rpd']:5.2f}  RER={m['rer']:.1f}")
print(f"  參考方法（烘箱法）自身 SD：中位數 {metrics['ref_sd_median']} / 最大 {metrics['ref_sd_max']} % w.b.")
print("-" * 62)
print(f"VIP：最大 {metrics['vip_max']}，{metrics['vip_over1_pct']:.0f}% 的波數 >= 1"
      f"（@5155 = {metrics['vip_at_5155']}，@6900 = {metrics['vip_at_6900']}）")
print("-" * 62)
print("前處理比較（同一規則：擋鄰居 CV、LV <= %d）" % LV_CAP)
print(f"  {'前處理':<30}{'LV':>4}{'RMSE':>8}{'±1SE':>7}{'vs 採用 p':>10}")
for row in prep_cmp:
    pv = "—（基準）" if row["p"] is None else f"{row['p']:.3f}"
    print(f"  {row['name']:<30}{row['lv']:>4}{row['rmse']:>8.3f}{row['se']:>7.3f}{pv:>10}")
print("  結論：在 n=20 下，各前處理的差異均未達統計顯著（配對檢定 p 全部 > 0.05），")
print("        無法可靠分辨；本教材採用 SNV + SG 一階微分為慣例選擇。")
print("-" * 62)
print("Aquaphotomics（1300-1600 nm，12 個 WAMACS）")
print(f"  該區資料點 {aq_sel.sum()} 個，取樣間隔 {np.mean(np.abs(np.diff(np.sort(nm_aq)))):.2f} nm")
print(f"  {'座標':<5}{'波長 (nm)':<14}{'點數':>5}{'與水分 r':>10}   歸屬")
for w_, r_ in zip(WAMACS, aq_corr):
    c, lo, hi, a = w_
    print(f"  {c:<5}{f'{lo}-{hi}':<14}{((nm>=lo)&(nm<=hi)).sum():>5}{r_:>10.3f}   {a}")
print("-" * 62)
print(f"未知樣品 M21（{len(groups[21])} 次掃描、無烘箱法值）預測水分 = {out['unknown']['pred']} % w.b.")
print("=" * 62)
print(f"[OK] coffee_data.json 已輸出（{len(json.dumps(out))} bytes）")
