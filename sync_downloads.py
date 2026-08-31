# -*- coding: utf-8 -*-
"""
sync_downloads.py — FT-NIR 教學資源同步工具
=========================================================
功能：
1. 由本檔內建的儲存格定義，重建可下載之 Jupyter Notebook
   「coffee_ftnir_pls_tutorial.ipynb」（檔案已存在時不覆蓋；
   如需強制重建請使用：python sync_downloads.py --rebuild）。
2. 將 coffee_ftnir_pls_tutorial.ipynb 與 coffee_ftnir_pls_tutorial.Rmd
   的最新內容注入「FTNIR_咖啡水分PLS迴歸教學網.html」的內嵌下載區
   （<script type="text/plain" id="embedded-ipynb/rmd">），
   讓單一 HTML 檔即使單獨分享也能下載兩份原始教材。

用法：
    python sync_downloads.py            # 同步注入（必要時重建 ipynb）
    python sync_downloads.py --rebuild  # 強制重建 ipynb 後注入
"""
import ast
import json
import os
import re
import sys
import uuid

BASE = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(BASE, "FTNIR_咖啡水分PLS迴歸教學網.html")
IPYNB_PATH = os.path.join(BASE, "coffee_ftnir_pls_tutorial.ipynb")
RMD_PATH = os.path.join(BASE, "coffee_ftnir_pls_tutorial.Rmd")

# =========================================================
# Jupyter Notebook 儲存格定義（"md" = Markdown，"code" = 程式碼）
# =========================================================
NB_CELLS = [
    ("md", """# FT-NIR 光譜 × PLS 化學計量學互動教材 — Python 實作演練

**咖啡豆乾燥水分監測（52% → 8.5% w.b.）與模型診斷**

本 Notebook 對應「FT-NIR 咖啡水分 PLS 迴歸教學網」第 6 章，完整涵蓋化學計量學工作流：讀取漫反射光譜 → SNV + Savitzky-Golay 前處理 → LOOCV 選模 → VIP 與效能指標 → NIPALS 演算法手刻。

**學習目標**
1. 讀取 FT-NIR 漫反射光譜矩陣與水分實測值（20 樣品 × 2001 波數點）
2. 實作 SNV 與 Savitzky-Golay 一階微分前處理
3. 以留一交叉驗證（LOOCV）選擇最佳潛在變量數
4. 計算 VIP 分數並解讀 RMSEC / RMSECV / R2 / RPD
5. 手刻 NIPALS 演算法理解 PLS 底層數學

**資料來源**：Ordoñez-Lozano et al. (2025) *Data in Brief* 59:111436 —
<https://doi.org/10.1016/j.dib.2025.111436> · Mendeley Data：<https://data.mendeley.com/datasets/7c6gx7rr6d/1>

> 完成後請回到教學網第 10 章進行「互動測驗與學習成效評估」！
"""),
    ("code", """# ============================================================
# 0. 環境與套件載入（若尚未安裝請先取消註解執行 pip 安裝行）
# ============================================================
# !pip install numpy pandas scipy scikit-learn matplotlib openpyxl

import numpy as np
import pandas as pd
import scipy.signal
import matplotlib.pyplot as plt

from sklearn.cross_decomposition import PLSRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import mean_squared_error, r2_score

print("套件載入完成")
"""),
    ("md", """## 1. 讀取咖啡光譜與水分數據

實際資料請自 [Mendeley Data](https://data.mendeley.com/datasets/7c6gx7rr6d/1) 下載：

- `FTNIR_Data.xlsx`：光譜矩陣，形狀 `(20, 2001)`，第一欄為波數（12000 → 4000 cm⁻¹）
- `Moisture_values.xlsx`：水分實測值，欄位 `Moisture (%w.b.)`

將兩個檔案與本 Notebook 置於同一資料夾即可直接讀取；若找不到檔案，將自動改用**教學用模擬光譜**（含 O-H 組合頻 5150 cm⁻¹、一階泛頻 6900 cm⁻¹、C-H/N-H 干擾峰與散射基線），確保全流程可完整演練。
"""),
    ("code", """def generate_demo_data(n_samples=20, n_points=2001, seed=42):
    \"\"\"產生教學用模擬 FT-NIR 光譜（含水分特徵峰與散射基線）\"\"\"
    rng = np.random.default_rng(seed)
    wn = np.linspace(12000, 4000, n_points)
    moisture = np.linspace(52.49, 8.50, n_samples)  # 濕基水分 52.49% -> 8.50%

    def gauss(x, mu, s):
        return np.exp(-0.5 * ((x - mu) / s) ** 2)

    X = np.zeros((n_samples, n_points))
    for peak, width, amp in [(5150, 120, 1.4), (6900, 150, 0.9)]:   # 水分特徵峰
        X += amp * (moisture / 52.49)[:, None] * gauss(wn, peak, width)
    for peak, width, amp in [(5750, 100, 0.5), (4700, 130, 0.4)]:   # 脂質/蛋白干擾峰
        X += amp * gauss(wn, peak, width)
    X += ((52.49 - moisture) / 44.0)[:, None] * 0.15 * (wn / 12000)  # 散射基線
    X += rng.normal(0, 0.005, X.shape)                               # 儀器雜訊
    return X, moisture, wn

try:
    spectra_df = pd.read_excel("FTNIR_Data.xlsx")
    moisture_df = pd.read_excel("Moisture_values.xlsx")
    wavenumbers = spectra_df.iloc[:, 0].to_numpy(dtype=float)
    X_raw = spectra_df.iloc[:, 1:].to_numpy(dtype=float)
    y = moisture_df["Moisture (%w.b.)"].to_numpy(dtype=float)
    print("已載入原始 Excel 資料：", X_raw.shape)
except Exception as exc:
    print(f"(未找到原始檔案：{exc}) -> 改用教學示範模擬資料")
    X_raw, y, wavenumbers = generate_demo_data()

print(f"X_raw 形狀: {X_raw.shape}")
print(f"水分範圍: {y.min():.2f} ~ {y.max():.2f} % w.b.")
"""),
    ("md", """## 2. 化學計量學光譜前處理（SNV + Savitzky-Golay）

- **SNV（標準常態變量轉換）**：對單條光譜做零均值、單位變異標準化，校正顆粒粒徑與光程差異造成的散射與基線位移。
- **Savitzky-Golay 一階微分**（窗口 21、二次多項式）：平滑雜訊的同時去除緩慢變化基線、解析重疊峰，凸顯水分吸收特徵。
"""),
    ("code", """def snv_transform(X):
    \"\"\"標準常態變量轉換 (Standard Normal Variate)\"\"\"
    return (X - np.mean(X, axis=1, keepdims=True)) / np.std(X, axis=1, keepdims=True)

X_snv = snv_transform(X_raw)
X_prep = scipy.signal.savgol_filter(X_snv, window_length=21, polyorder=2, deriv=1, axis=1)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
for i in range(X_raw.shape[0]):
    axes[0].plot(wavenumbers, X_raw[i], lw=0.6, alpha=0.7)
    axes[1].plot(wavenumbers, X_prep[i], lw=0.6, alpha=0.7)
axes[0].set(title="Raw FT-NIR spectra", xlabel="Wavenumber (cm-1)", ylabel="Absorbance")
axes[1].set(title="SNV + SG 1st derivative", xlabel="Wavenumber (cm-1)", ylabel="dA/dv")
for ax in axes:
    ax.invert_xaxis()
plt.tight_layout()
plt.show()
"""),
# ---- CELLS_PART2 ----
    ("md", """## 3. PLS 迴歸與留一交叉驗證（LOOCV）挑選最佳成分數

以 LOOCV 計算各潛在變量數（LVs）之 **RMSECV** 與 **R2CV**，取 RMSECV 最小者作為最佳成分數，避免過擬合。
"""),
    ("code", """loo = LeaveOneOut()
max_comps = 6
rmsecv_scores, r2cv_scores = [], []

for n_comp in range(1, max_comps + 1):
    pls = PLSRegression(n_components=n_comp, scale=False)  # SNV 已標準化；不額外縮放以與手刻 NIPALS 一致
    y_cv_pred = cross_val_predict(pls, X_prep, y, cv=loo).ravel()
    rmse = np.sqrt(mean_squared_error(y, y_cv_pred))
    r2 = r2_score(y, y_cv_pred)
    rmsecv_scores.append(rmse)
    r2cv_scores.append(r2)
    print(f"LVs = {n_comp}: RMSECV = {rmse:.3f} % w.b., R2_CV = {r2:.4f}")

n_opt = int(np.argmin(rmsecv_scores)) + 1
print()
print(f"--> 最佳潛在變量 (Optimal LVs): {n_opt}")

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(range(1, max_comps + 1), rmsecv_scores, "o-", color="#b45309", label="RMSECV")
ax2 = ax.twinx()
ax2.plot(range(1, max_comps + 1), r2cv_scores, "s--", color="#2563eb", label="R2_CV")
ax.set(xlabel="Number of LVs", ylabel="RMSECV (% w.b.)")
ax2.set(ylabel="R2 (CV)")
ax.set_xticks(range(1, max_comps + 1))
fig.legend(loc="upper right", bbox_to_anchor=(0.88, 0.88))
plt.tight_layout()
plt.show()
"""),
    (r"md", r"""## 4. 建立最佳模型、計算 VIP 分數與效能指標

**VIP（變數投影重要性）**：

$$VIP_j = \sqrt{\dfrac{p \sum_a SSY_a \, w_{ja}^2}{\sum_a SSY_a}}$$

- **VIP > 1** 視為對預測重要的波數，可用於特徵波長篩選。
- **RPD = SD(y)/RMSECV > 3.0** 代表模型極優，可應用於品質監控。
"""),
    ("code", """pls_model = PLSRegression(n_components=n_opt, scale=False)  # SNV 已標準化；不額外縮放以與手刻 NIPALS 一致
pls_model.fit(X_prep, y)
y_pred_cal = pls_model.predict(X_prep).ravel()

def calculate_vip(model):
    \"\"\"計算變數投影重要性 (Variable Importance in Projection)\"\"\"
    t = model.x_scores_
    w = model.x_weights_
    q = model.y_loadings_
    p, a = w.shape
    ssy = np.sum((q ** 2) * (t.T @ t), axis=1)
    w_norm = w / np.linalg.norm(w, axis=0)
    weight_sum = np.sum(ssy * (w_norm ** 2), axis=1)
    return np.sqrt(p * weight_sum / np.sum(ssy))

vip_scores = calculate_vip(pls_model)

rmsec = np.sqrt(mean_squared_error(y, y_pred_cal))
r2_cal = r2_score(y, y_pred_cal)
rpd = np.std(y) / rmsecv_scores[n_opt - 1]

print("==========================================")
print(f"校正集決定係數 (R2_cal): {r2_cal:.4f}")
print(f"校正集均方根誤差 (RMSEC): {rmsec:.3f} % w.b.")
print(f"交叉驗證均方根誤差 (RMSECV): {rmsecv_scores[n_opt - 1]:.3f} % w.b.")
print(f"性能對偏差比率 (RPD): {rpd:.2f} (RPD > 3.0 代表模型極優)")
print("==========================================")

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
axes[0].scatter(y, y_pred_cal, c="#8b5cf6", alpha=0.8)
lims = [min(y.min(), y_pred_cal.min()), max(y.max(), y_pred_cal.max())]
axes[0].plot(lims, lims, "k--", lw=1)
axes[0].set(title="Predicted vs Actual", xlabel="Actual moisture (% w.b.)", ylabel="Predicted (% w.b.)")
axes[1].plot(wavenumbers, vip_scores, color="#6366f1", lw=0.8)
axes[1].axhline(1.0, color="#e11d48", ls="--")
axes[1].set(title="VIP scores", xlabel="Wavenumber (cm-1)", ylabel="VIP")
axes[1].set_ylim(0, max(1.5, vip_scores.max() * 1.1))
for ax in axes:
    ax.invert_xaxis()
plt.tight_layout()
plt.show()

print(f"VIP > 1.0 的重要波數數量: {int(np.sum(vip_scores > 1.0))}")
"""),
    ("md", """## 5. 進階：NIPALS PLS-1 演算法純 NumPy 手刻（理解底層）

逐成分迭代：權重 **w** → 得分 **t** → 載荷 **p, q** → 矩陣剝離（Deflation）；最後以 $B = W(P^T W)^{-1} q$ 得到迴歸係數。
"""),
    ("code", """class NIPALS_PLS1:
    \"\"\"純 NumPy 實作之 NIPALS PLS-1 迴歸器\"\"\"

    def __init__(self, n_components=3, max_iter=500, tol=1e-7):
        self.n_components = n_components
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X, y):
        n, p = X.shape
        self.x_mean_ = np.mean(X, axis=0)
        self.y_mean_ = np.mean(y)
        X_res = X - self.x_mean_
        y_res = (y - self.y_mean_).reshape(-1, 1)
        self.T = np.zeros((n, self.n_components))
        self.P = np.zeros((p, self.n_components))
        self.W = np.zeros((p, self.n_components))
        self.Q = np.zeros(self.n_components)
        for a in range(self.n_components):
            w = (X_res.T @ y_res) / np.linalg.norm(X_res.T @ y_res)  # 1. 權重
            t = X_res @ w                                            # 2. 得分
            p_load = (X_res.T @ t) / (t.T @ t)                       # 3. 載荷 p
            q_load = (y_res.T @ t) / (t.T @ t)                       #    載荷 q
            X_res = X_res - t @ p_load.T                             # 4. 矩陣剝離
            y_res = y_res - t * q_load
            self.T[:, a], self.P[:, a] = t.ravel(), p_load.ravel()
            self.W[:, a], self.Q[a] = w.ravel(), float(q_load)
        self.W_star = self.W @ np.linalg.pinv(self.P.T @ self.W)
        self.coef_ = self.W_star @ self.Q
        return self

    def predict(self, X):
        return (X - self.x_mean_) @ self.coef_ + self.y_mean_

nipals_model = NIPALS_PLS1(n_components=n_opt).fit(X_prep, y)

r = np.corrcoef(pls_model.coef_.ravel(), nipals_model.coef_.ravel())[0, 1]
print(f"sklearn 與手刻 NIPALS 迴歸係數之相關係數 r = {r:.6f}")

plt.figure(figsize=(5.5, 4.5))
plt.scatter(pls_model.coef_.ravel(), nipals_model.coef_.ravel(), s=8, alpha=0.5, color="#0ea5e9")
plt.xlabel("sklearn PLSRegression coef")
plt.ylabel("NIPALS coef")
plt.title("Coefficient agreement")
plt.tight_layout()
plt.show()
"""),
    ("md", """## 6. 課後練習與自我評量

1. 將 `max_comps` 改為 8，觀察 RMSECV 曲線何處開始上升（過擬合）。
2. 改用「僅 SNV、不做 SG 微分」重新建模，比較 RMSECV 與 VIP 圖差異。
3. 僅保留 VIP > 1.0 的波數重建 PLS 模型，討論特徵篩選的優缺點。
4. 挑戰：將 `NIPALS_PLS1` 擴充為支援多變數 y 的 PLS2。

完成後，回到教學網進行 **第 10 章「互動測驗與學習成效評估」**（10 題選擇題、即時解析與弱點章節分析），檢核學習成效！
"""),
]
# ---- MAIN_PART ----

NB_META = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.10"},
}


def build_notebook():
    """由 NB_CELLS 重建 Jupyter Notebook（nbformat 4.5）"""
    cells = []
    for kind, source in NB_CELLS:
        cell = {
            "cell_type": kind,
            "id": uuid.uuid4().hex[:8],
            "metadata": {},
            "source": source.strip() + "\n",
        }
        if kind == "code":
            cell["execution_count"] = None
            cell["outputs"] = []
        cells.append(cell)

    nb = {
        "cells": cells,
        "metadata": dict(NB_META),
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    with open(IPYNB_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"已產生 {os.path.basename(IPYNB_PATH)}（{len(cells)} 個儲存格）")


def inject():
    """將 ipynb / Rmd 內容注入 HTML 內嵌下載區（可重複執行）"""
    with open(HTML_PATH, "r", encoding="utf-8", newline="") as f:
        html = f.read()
    for marker_id, path in (("embedded-ipynb", IPYNB_PATH), ("embedded-rmd", RMD_PATH)):
        with open(path, "r", encoding="utf-8", newline="") as f:
            content = f.read()
        if "</script" in content.lower():
            raise SystemExit(f"錯誤：{os.path.basename(path)} 含有 '</script>'，無法安全內嵌。")
        pattern = re.compile(
            r'(<script type="text/plain" id="' + marker_id + r'">)(.*?)(</script>)',
            re.DOTALL,
        )
        if not pattern.search(html):
            raise SystemExit(f"錯誤：HTML 找不到內嵌區塊 id={marker_id}，請確認教學網結構。")
        html = pattern.sub(lambda m: m.group(1) + content + m.group(3), html, count=1)
    with open(HTML_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(html)
    print("已將 .ipynb / .Rmd 內容注入教學網內嵌下載區。")


def validate():
    """驗證 ipynb JSON 有效、程式儲存格語法可解析、Rmd 結構完整"""
    with open(IPYNB_PATH, "r", encoding="utf-8") as f:
        nb = json.load(f)
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    for cell in code_cells:
        ast.parse(cell["source"])
    src = open(RMD_PATH, encoding="utf-8").read()
    assert src.lstrip().startswith("---"), "Rmd 缺少 YAML front matter"
    fences = sum(1 for line in src.splitlines() if line.strip().startswith("```"))
    assert fences % 2 == 0, "Rmd 程式碼區塊圍欄不對稱"
    print(f"驗證通過：ipynb JSON 有效（{len(code_cells)} 個程式儲存格語法正確）；Rmd 圍欄對稱（{fences // 2} 個 chunks）。")


def main():
    if "--rebuild" in sys.argv or not os.path.exists(IPYNB_PATH):
        build_notebook()
    else:
        print("ipynb 已存在，沿用現有檔案（如需重建請加 --rebuild）")
    inject()
    validate()


if __name__ == "__main__":
    main()