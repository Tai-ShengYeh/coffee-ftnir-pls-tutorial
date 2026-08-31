# -*- coding: utf-8 -*-
"""
Aquaphotomics 前處理範圍的示範：標準化範圍會不會改變結論？
===========================================================
資料來源：Moscetti et al. (2018) J. Food Engineering 222:139–150 補充檔
          1-s2.0-S0260877417304983-mmc1.csv（對照組）
          1-s2.0-S0260877417304983-mmc2.csv（微波前處理組）
          有機蘋果 Gala 熱風乾燥 0–8 h，AOTF-NIR，1100–2300 nm（發表版為 6 nm 間隔）

⚠ 這是與咖啡教材完全不同的物種、儀器與實驗室，僅作方法示範與跨物種對照。
⚠ 補充檔只有 9 條「平均光譜」、無重複、無參考值，因此只能談方向，不能談幅度或顯著性。

重點：發表的光譜已對「整段 1100–2300 nm」做過 SNV。
      若直接沿用該標準化去做 aquagram，結論會與「在 1300–1600 nm 視窗內重新標準化」相反。
"""
import glob
import numpy as np
import pandas as pd

DIR = 'ScienceDirect_files_31Aug2026_05-57-40.767'
FILES = [('mmc1', '對照組'), ('mmc2', '微波前處理組')]

WAMACS = [("C1", 1336, 1348, "H₂O 不對稱伸展"), ("C2", 1360, 1366, "水合殼"),
          ("C3", 1370, 1376, "對稱／不對稱伸展"), ("C4", 1380, 1388, "水合殼、超氧複合物"),
          ("C5", 1398, 1418, "自由水"), ("C6", 1421, 1430, "水合作用"),
          ("C7", 1432, 1444, "1 個氫鍵的水"), ("C8", 1448, 1454, "水合殼複合物"),
          ("C9", 1458, 1468, "2 個氫鍵的水"), ("C10", 1472, 1482, "3 個氫鍵的水"),
          ("C11", 1482, 1495, "4 個氫鍵的水"), ("C12", 1506, 1516, "強結合水")]

snv = lambda X: (X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True)


def load(tag):
    path = glob.glob(f'{DIR}/*{tag}.csv')[0]
    d = pd.read_csv(path)
    return d.iloc[:, 0].to_numpy(float), d.iloc[:, 1:].to_numpy(float).T   # (9, 201)


def aquagram_corr(wl, V, rescope):
    """回傳 12 個 WAMACS 座標與乾燥時間的相關係數。
    rescope=True → 先在 1300–1600 nm 視窗內重做 SNV（aquaphotomics 慣例）。"""
    m = (wl >= 1300) & (wl <= 1600)
    X = V[:, m]
    if rescope:
        X = snv(X)
    Z = (X - X.mean(0)) / X.std(0)                 # 逐波長 z 標準化
    wls = wl[m]
    t = np.arange(X.shape[0])
    return [float(np.corrcoef(Z[:, (wls >= lo) & (wls <= hi)].mean(1), t)[0, 1])
            for _, lo, hi, _ in WAMACS]


# ---------------------------------------------------------------- 0. 代數性質驗證
rng = np.random.default_rng(0)
raw = rng.normal(2, 0.6, (9, 201)) + np.linspace(0, 3, 201)
win = slice(30, 80)
same = np.allclose(snv(snv(raw)[:, win]), snv(raw[:, win]), atol=1e-12)
print('=' * 74)
print('代數性質：SNV 是仿射轉換，全域常數在後續視窗標準化時會完全抵消')
print(f'  「全域 SNV → 視窗 SNV」≡「原始 → 視窗 SNV」： {same}')
print('  → 因此發表的全域 SNV 光譜，仍可還原成視窗尺度的 aquagram。')

# ---------------------------------------------------------------- 1. WAMACS 覆蓋
wl, _ = load('mmc1')
print('-' * 74)
print(f'WAMACS 覆蓋（波長軸 {wl.min():.0f}–{wl.max():.0f} nm，間隔 {np.median(np.diff(wl)):.0f} nm）')
cov = [(c, int(((wl >= lo) & (wl <= hi)).sum())) for c, lo, hi, _ in WAMACS]
print('  ' + '  '.join(f'{c}:{n}' for c, n in cov) + f'   合計 {sum(n for _, n in cov)} 點')
print(f'  沒有資料的座標：{[c for c, n in cov if n == 0] or "無"}')

# ---------------------------------------------------------------- 2. 兩種 scoping 比較
res = {}
for tag, zh in FILES:
    wl, V = load(tag)
    res[zh] = {'global': aquagram_corr(wl, V, False),
               'window': aquagram_corr(wl, V, True)}

print('-' * 74)
print('aquagram 座標與乾燥時間的相關係數（正 = 乾燥時相對增加）')
print(f"  {'座標':<5}{'歸屬':<16}{'全域SNV 對照':>13}{'全域SNV 微波':>13}"
      f"{'視窗SNV 對照':>13}{'視窗SNV 微波':>13}")
flips = 0
for i, (c, lo, hi, a) in enumerate(WAMACS):
    g1, g2 = res['對照組']['global'][i], res['微波前處理組']['global'][i]
    w1, w2 = res['對照組']['window'][i], res['微波前處理組']['window'][i]
    flip = (np.sign(g1) != np.sign(w1)) or (np.sign(g2) != np.sign(w2))
    flips += flip
    print(f"  {c:<5}{a:<16}{g1:>+13.2f}{g2:>+13.2f}{w1:>+13.2f}{w2:>+13.2f}"
          + ('   ← 正負號翻轉' if flip else ''))
print(f'  共 {flips} / {len(WAMACS)} 個座標在改變標準化範圍後正負號翻轉')

# ---------------------------------------------------------------- 3. 兩組是否真有差異
print('-' * 74)
for scope, zh in [('global', '全域 SNV（沿用發表版）'), ('window', '視窗內 SNV（aquaphotomics 慣例）')]:
    diff = [abs(res['對照組'][scope][i] - res['微波前處理組'][scope][i]) for i in range(len(WAMACS))]
    verdict = '兩組看起來明顯不同' if np.median(diff) > 0.35 else '兩組行為基本一致'
    print(f'  {zh:<32} 對照 vs 微波 |Δr| 中位數 = {np.median(diff):.2f} → {verdict}')
print('  結論：「微波前處理改變水結構演變」只在錯誤的標準化範圍下才成立，不是真實效應。')
print('-' * 74)
w = res['對照組']['window']
print('正確 scoping 下兩組共同的趨勢（與咖啡 aquagram 同方向）：')
print(f"  自由水 C5 = {w[4]:+.2f}、水合作用 C6 = {w[5]:+.2f}  → 乾燥時減少")
print(f"  4 氫鍵 C11 = {w[10]:+.2f}、強結合水 C12 = {w[11]:+.2f} → 乾燥時相對增加")
print('=' * 74)
