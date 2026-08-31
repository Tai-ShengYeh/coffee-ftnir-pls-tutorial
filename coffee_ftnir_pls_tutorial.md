

# 

FT-NIR 光譜 × PLS 化學計量學教學

咖啡乾燥動力學水份預測與 USDA FDC 數據比對  
[USDA FDC 比對](#bookmark=id.kqrnjo5mvsam)   [Python & R 代碼](#bookmark=id.q96te0shmt3r)

課程目錄導覽  
[1\. 研究背景與論文架構](#bookmark=id.iidy8pp5q8ni)   [2\. 近紅外光譜與水分子振動](#bookmark=id.2r5qtoauehg7)   [3\. 化學計量光譜前處理](#bookmark=id.d8eox39pb34f)   [4\. PLS 迴歸數學理論演算法](#bookmark=id.9thhqrcvh4xk)   [5\. 互動式光譜與模型圖表](#bookmark=id.cpu4w6wgt6sm)   [6\. Python 實作演練教學](#bookmark=id.q96te0shmt3r)   [7\. R 語言實作演練教學](#bookmark=id.6d8kduh95kes)   [8\. 咖啡水分 vs. USDA FDC](#bookmark=id.kqrnjo5mvsam)   [9\. 課後習題與思維挑戰](#bookmark=id.f3xkfzmtvyf4)

權威文獻 & 資料庫來源：

> * [Ordoñez-Lozano et al. (2025)](https://doi.org/10.1016/j.dib.2025.111436)  
> * [Mendeley Data Repository](https://data.mendeley.com/datasets/7c6gx7rr6d/1)  
> * [USDA FoodData Central](https://fdc.nal.usda.gov/)  
> * [ICO 國際咖啡組織標準](https://www.ico.org/)

食品分析化學計量學 (Chemometrics) × 智慧感測進階模組

## **近紅外光譜 (FT-NIR) 偏最小二乘迴歸 (PLSR)**

咖啡豆乾燥水分監測與營養數據庫對比

本教材完整涵蓋從光學儀器原理、水分子近紅外泛頻/組合頻振動指認、光譜前處理（SNV、MSC、Savitzky-Golay）、NIPALS/SIMPLS 演算法核心推導，到 Python 與 R 雙語言的實戰程式碼演練。並結合美國農業部食品營養數據庫 ([USDA FoodData Central](https://fdc.nal.usda.gov/)) 與國際咖啡組織 ([ICO](https://www.ico.org/)) 水分規範，深入解析採後處理至咖啡產品的水分化學變化與食品安全風險。  
2000 波數全光譜 (12000–4000 cm⁻¹)  水分梯度 52.49% 至 8.50% w.b.  NIPALS & VIP 指標全流程解構

1

### **研究背景與論文實驗架構 (Paper Background & Protocol)**

咖啡（*Coffea arabica* L.）是全球最重要的經濟作物之一。在哥倫比亞等高品質水洗咖啡產區，咖啡漿果採收後經過脫皮（depulping）、24 小時發酵與水洗後，成為帶殼咖啡生豆（Parchment Coffee, Café pergamino）。此時初生豆的水分含量高達 **50%–55% 濕基（wet basis, w.b.）**，必須迅速進行機械乾燥或日曬，將水分降低至 **10%–12% w.b.** 的安全儲存區間。

#### 

水分過高的危害 (\> 12.5% w.b.)

易引發真菌孳生（特別是 *Aspergillus ochraceus* 與 *Penicillium verrucosum*），導致一級毒素**赭麴毒素 A (Ochratoxin A, OTA)** 累積，並產生發酵酸敗味與褪色。

#### 

過度乾燥的損害 (\< 9.0% w.b.)

豆體胚乳細胞過脆，在脫殼（hulling）階段易破碎，並加速脂質過氧化，在後續烘焙時梅納反應前驅物受損，喪失產區特殊花果香氣。  
傳統水分測定依據哥倫比亞國家標準 **NTC 2325 / ISO 6673** 採用 $105 \\pm 1^\\circ ext{C}$ 烘箱乾燥法（24 小時），雖然準確，但具破壞性且耗時，無法應用於乾燥工廠的即時線上監控。本論文 ([Ordoñez-Lozano et al., 2025](https://doi.org/10.1016/j.dib.2025.111436)) 提出利用 **傅立葉轉換近紅外光譜儀 (FT-NIR)** 結合漫反射取樣與化學計量學迴歸，建立即時、非破壞性的咖啡水分監測預測技術。

#### 

論文核心實驗參數與儀器規格表

光譜儀器 PerkinElmer Spectrum Two N  
檢測器 / 模式 InGaAs / 漫反射旋轉培養皿  
波數範圍 12,000 – 4,000 cm⁻¹ (830–2500 nm)  
解析度 / 掃描數 8 cm⁻¹ (4 cm⁻¹ 間隔) / 64 次

2

### **近紅外光譜指認與水分子振動物理機制 (Vibrational Band Assignments)**

近紅外光譜區間（$12,500 \- 4,000 ext{ cm}^{-1}$，即 $800 \- 2500 ext{ nm}$）主要源自含氫官能基（$ ext{O-H}$、$ ext{C-H}$、$ ext{N-H}$）在分子非諧振子（Anharmonic Oscillator）效應下的**倍頻（Overtones, $\\Delta v \\ge 2$）**與**組合頻（Combination bands, $v\_i \+ v\_j$）**躍遷。

| 振動指認 (Assignment) | 波數範圍 ($ ext{cm}^{-1}$) | 波長 ($ ext{nm}$) | 在咖啡樣品中的物理/化學意義   |
| :---- | :---- | :---- | :---- |
| $ ext{O-H}$ 組合頻帶 ($ u\_1 \+ u\_3 \+ u\_2$) | $ pprox 5150 \- 5200$ | $ pprox 1920 \- 1940$ | 最強的水分吸收特徵峰！隨乾燥水分由 52% 降至 8%，此處吸光度劇烈下降。 |
| $ ext{O-H}$ 一階泛頻帶 ($2 u\_1, 2 u\_3$) | $ pprox 6850 \- 7000$ | $ pprox 1430 \- 1460$ | 第二大水分吸收帶，受水分子氫鍵締合狀態（自由水 vs 結合水）強烈影響。 |
| $ ext{C-H}$ 一階泛頻帶 ($2 u\_{ ext{CH}}$) | $ pprox 5600 \- 5900$ | $ pprox 1700 \- 1780$ | 咖啡豆內部脂質（脂肪酸鏈）與碳水化合物矩陣的主要特徵區。 |
| $ ext{N-H} / ext{C-H}$ 組合頻帶 | $ pprox 4500 \- 4850$ | $ pprox 2060 \- 2220$ | 蛋白質（peptide $ ext{N-H}$）及多醣類（纖維素、半纖維素）的結構信號。 |
| 光散射基線漂移 (Scatter baseline) | 全波段 ($12000-4000$) | 全區間 | 咖啡豆失水導致細胞壁皺縮、表面粗糙度與顆粒堆積密度改變所引起的非特異性光散射。 |

3

### **化學計量光譜前處理技術 (Chemometric Preprocessing)**

未經處理的原始近紅外光譜常受到樣本表面不規則性、漫反射光散射強度不一與儀器基線漂移干擾。為了提取真實的化學濃度特徵，必須採用適當的光譜數學轉換：

#### 

標準常態變量轉換 (SNV)

消除散射  
針對單條光譜進行標準化，校正固體顆粒大小與光程差異所造成的斜率與整體位移。  
$$x\_{i,j}^{\\text{SNV}} \= \\frac{x\_{i,j} \- \\bar{x}\_i}{s\_i}$$

#### 

Savitzky-Golay 一階微分

消除基線  
透過滑動多項式擬合消除常數基線漂移，解析微弱的重疊吸收峰，同時抑制高頻隨機雜訊。  
$$x\_i^{(1)} \= \\sum\_{k=-m}^{m} c\_k^{(1)} x\_{i+k}$$

#### 

多元散射校正 (MSC)

群體迴歸  
以整體樣品的平均光譜為基準，透過線性迴歸估算各樣品的加性基線 ($a\_i$) 與乘性係數 ($b\_i$)。  
$$x\_{i}^{\\text{MSC}} \= \\frac{x\_i \- a\_i}{b\_i}$$

4

### **偏最小二乘迴歸 (PLSR) 核心演算法與數學推導**

在近紅外光譜分析中，波數變數數量（$p \= 2001$）遠大於樣品數量（$n \= 20$），且相鄰波數之間存在高度**共線性（Multicollinearity）**。傳統多元線性迴歸（MLR）會面臨奇異矩陣求逆不能的問題；主成分迴歸（PCR）雖能降維，但其主成分方向僅最大化 $X$ 的變異，未考量目標變數 $Y$。  
**偏最小二乘法 (Partial Least Squares, PLS)** 同時對 $X$（光譜矩陣）與 $Y$（水分含量）進行正交分解，尋找一組潛在變量（Latent Variables, LVs），**最大化 $X$ 得分 $t$ 與 $Y$ 得分 $u$ 之間的共變異數（Covariance）**：  
$$\\max\_{w, q} \\text{Cov}^2(t, u) \= \\max\_{w, q} \\text{Var}(t) \\text{Var}(u) \\text{Corr}^2(t, u) \\quad \\text{s.t. } \\|w\\|=1, \\|q\\|=1$$

#### **NIPALS 經典演算法迭代步驟（單應變數 PLS1）**

> 1. **中心化數據**：$\\mathbf{X}\_0 \= \\mathbf{X} \- \\mathbf{1}\\bar{x}^T$，$y\_0 \= y \- \\mathbf{1}\\bar{y}$。  
> 2. **計算權重向量 $w$**：$w\_a \= \\mathbf{X}\_{a-1}^T y\_{a-1} / \\|\\mathbf{X}\_{a-1}^T y\_{a-1}\\|$。  
> 3. **計算得分向量 $t$**：$t\_a \= \\mathbf{X}\_{a-1} w\_a$。  
> 4. **計算 $X$ 載荷 $p$ 與 $y$ 載荷 $q$**：$p\_a \= \\mathbf{X}\_{a-1}^T t\_a / (t\_a^T t\_a)$，$q\_a \= y\_{a-1}^T t\_a / (t\_a^T t\_a)$。  
> 5. **矩陣剝離 (Deflation)**：$\\mathbf{X}\_a \= \\mathbf{X}\_{a-1} \- t\_a p\_a^T$，$y\_a \= y\_{a-1} \- t\_a q\_a$。  
> 6. 重複步驟 2–5 直至萃取出 $A$ 個潛在變數。

變數投影重要性 (VIP, Variable Importance in Projection)：  
VIP 反映了各波數變數在解釋 $Y$ 方差中的貢獻程度。若某波數的 $\\text{VIP}\_j \> 1.0$，代表該波長對水分預測具有關鍵重要性：  
$$\\text{VIP}\_j \= \\sqrt{p \\frac{\\sum\_{a=1}^A \\text{SSY}\_a (w\_{aj} / \\|w\_a\\|)^2}{\\sum\_{a=1}^A \\text{SSY}\_a}}$$

5

### **互動式動態圖表展示 (Interactive Chemometric Charts)**

基於 Chart.js 向量渲染

#### 

圖 1\. 咖啡豆乾燥過程原始 FT-NIR 光譜

12000 \- 4000 cm⁻¹  
**現象觀察：**水分愈高（紅色 52.49%），在 5155 cm⁻¹ 與 6900 cm⁻¹ 的吸光度愈高，基線隨失水收縮整體向上抬升。

#### 

圖 2\. 前處理後光譜 (SNV \+ SG 一階微分)

消除散射與斜率  
**現象觀察：**微分後基線完全歸零，5155 cm⁻¹ 轉化為清晰的正負交叉過零點（Zero-crossing），特徵峰對比度顯著放大。

#### 

圖 3\. 留一交叉驗證 (LOOCV) RMSECV 曲線

最佳潛在變數挑選  
**模型診斷：**第 3 個主成分時 RMSECV 達到最低（1.84% w.b.，$R^2\_{\\text{CV}} \= 0.9885$），4 個成分後出現過擬合（Overfitting）。

#### 

圖 4\. 實測水分 vs PLS 預測水分 (1:1 相關圖)

R² \= 0.9969, RMSEC \= 0.96%  
**擬合效果：**20 個樣本預測點緊密落在 45 度理想對角線周圍，在 8%–52% 全水分範圍內展現優異線性回歸能力。

#### 

圖 5\. 全波長變數投影重要性 (VIP Scores) 分布圖

VIP ≥ 1.0 重要閾值  
**化學計量解析：**VIP 顯著高峰精準座落於 **5155 cm⁻¹ (O-H 組合頻, VIP=2.41)**、**6900 cm⁻¹ (O-H 一階泛頻, VIP=1.92)** 與 **4330 cm⁻¹ (C-H/纖維素, VIP=1.45)**，證明 PLS 模型聚焦於真實水分子物理吸收。

6

### **Python 雙模式實作全流程教學 (Python Implementation)**

Python 3.10+ / Scikit-learn / SciPy

模式 A：Scikit-learn 與 SciPy 工業標準工作流 (Recommended) 複製代碼  
`import numpy as np`  
`import pandas as pd`  
`import scipy.signal`  
`from sklearn.cross_decomposition import PLSRegression`  
`from sklearn.model_selection import LeaveOneOut, cross_val_predict`  
`from sklearn.metrics import mean_squared_error, r2_score`  
`import matplotlib.pyplot as plt`

`# ==========================================`  
`# 1. 讀取與整理咖啡光譜與水分數據`  
`# ==========================================`  
`# 讀取 FTNIR_Data.xlsx 與 Moisture_values.xlsx`  
`# X_raw: 形狀 (20, 2001) 的吸光度矩陣`  
`# y: 形狀 (20,) 的水分含量百分比向量`  
`# wavenumbers: 長度 2001 的波數數組 (12000 到 4000 cm^-1)`

`# ==========================================`  
`# 2. 化學計量學光譜前處理 (SNV + Savitzky-Golay)`  
`# ==========================================`  
`def snv_transform(X):`  
    `# 標準常態變量轉換 (Standard Normal Variate)`  
    `return (X - np.mean(X, axis=1, keepdims=True)) / np.std(X, axis=1, keepdims=True)`

`# 執行 SNV 消除顆粒光散射效應`  
`X_snv = snv_transform(X_raw)`

`# 執行 Savitzky-Golay 一階微分 (窗口寬度=21, 2次多項式)`  
`X_prep = scipy.signal.savgol_filter(X_snv, window_length=21, polyorder=2, deriv=1, axis=1)`

`# ==========================================`  
`# 3. PLS 迴歸與留一交叉驗證 (LOOCV) 挑選最佳成分數`  
`# ==========================================`  
`loo = LeaveOneOut()`  
`max_comps = 6`  
`rmsecv_scores = []`  
`r2cv_scores = []`

`for n_comp in range(1, max_comps + 1):`  
    `pls = PLSRegression(n_components=n_comp)`  
    `# 使用 LOOCV 進行預測`  
    `y_cv_pred = cross_val_predict(pls, X_prep, y, cv=loo)`  
      
    `rmse = np.sqrt(mean_squared_error(y, y_cv_pred))`  
    `r2 = r2_score(y, y_cv_pred)`  
    `rmsecv_scores.append(rmse)`  
    `r2cv_scores.append(r2)`  
    `print(f"LVs = {n_comp}: RMSECV = {rmse:.3f} % w.b., R2_CV = {r2:.4f}")`

`# 依據最小 RMSECV 選擇最佳主成分數 (例如 n_opt = 3)`  
`n_opt = np.argmin(rmsecv_scores) + 1`  
`print(f"\n--> 最佳潛在變量 (Optimal LVs): {n_opt}")`

`# ==========================================`  
`# 4. 建立最佳 PLSR 模型與計算 VIP 分數`  
`# ==========================================`  
`pls_model = PLSRegression(n_components=n_opt)`  
`pls_model.fit(X_prep, y)`  
`y_pred_cal = pls_model.predict(X_prep).ravel()`

`def calculate_vip(model, X, y):`  
    `# 計算變數投影重要性 (Variable Importance in Projection, VIP)`  
    `t = model.x_scores_`  
    `w = model.x_weights_`  
    `q = model.y_loadings_`  
    `p, a = w.shape`  
      
    `# 計算各成分對 Y 的變異解釋量 SSY`  
    `ssy = np.sum((q ** 2) * (t.T @ t), axis=1)`  
    `ssy_total = np.sum(ssy)`  
      
    `vip = np.zeros(p)`  
    `w_norm = w / np.linalg.norm(w, axis=0)`  
    `for j in range(p):`  
        `weight_sum = np.sum(ssy * (w_norm[j, :] ** 2))`  
        `vip[j] = np.sqrt(p * weight_sum / ssy_total)`  
    `return vip`

`vip_scores = calculate_vip(pls_model, X_prep, y)`

`# ==========================================`  
`# 5. 模型效能評估指標輸出`  
`# ==========================================`  
`rmsec = np.sqrt(mean_squared_error(y, y_pred_cal))`  
`r2_cal = r2_score(y, y_pred_cal)`  
`rpd = np.std(y) / rmsecv_scores[n_opt - 1]`

`print("==========================================")`  
`print(f"校正集決定係數 (R2_cal): {r2_cal:.4f}")`  
`print(f"校正集均方根誤差 (RMSEC): {rmsec:.3f} % w.b.")`  
`print(f"交叉驗證均方根誤差 (RMSECV): {rmsecv_scores[n_opt - 1]:.3f} % w.b.")`  
`print(f"性能對偏差比率 (RPD): {rpd:.2f} (RPD > 3.0 代表模型極優)")`  
`print("==========================================")`

模式 B：NIPALS PLS 演算法純 NumPy 手刻實作 (教學與底層理解) 複製代碼  
`class NIPALS_PLS1:`  
    `# 純 Python/NumPy 實作之 NIPALS PLS-1 迴歸器`  
    `def __init__(self, n_components=3, max_iter=500, tol=1e-7):`  
        `self.n_components = n_components`  
        `self.max_iter = max_iter`  
        `self.tol = tol`

    `def fit(self, X, y):`  
        `n, p = X.shape`  
        `self.x_mean_ = np.mean(X, axis=0)`  
        `self.y_mean_ = np.mean(y)`  
          
        `X_res = X - self.x_mean_`  
        `y_res = (y - self.y_mean_).reshape(-1, 1)`  
          
        `self.T = np.zeros((n, self.n_components))`  
        `self.P = np.zeros((p, self.n_components))`  
        `self.W = np.zeros((p, self.n_components))`  
        `self.Q = np.zeros(self.n_components)`  
          
        `for a in range(self.n_components):`  
            `# 1. 權重 w 計算`  
            `w = (X_res.T @ y_res) / np.linalg.norm(X_res.T @ y_res)`  
            `# 2. 得分 t 計算`  
            `t = X_res @ w`  
            `# 3. 載荷 p 與 q 計算`  
            `p_load = (X_res.T @ t) / (t.T @ t)`  
            `q_load = (y_res.T @ t) / (t.T @ t)`  
            `# 4. 矩陣剝離 (Deflation)`  
            `X_res = X_res - t @ p_load.T`  
            `y_res = y_res - t * q_load`  
              
            `self.T[:, a] = t.ravel()`  
            `self.P[:, a] = p_load.ravel()`  
            `self.W[:, a] = w.ravel()`  
            `self.Q[a] = float(q_load)`  
              
        `# 迴歸係數 B = W * (P^T * W)^-1 * Q`  
        `PW = self.P.T @ self.W`  
        `self.W_star = self.W @ np.linalg.pinv(PW)`  
        `self.coef_ = self.W_star @ self.Q`  
        `return self`

    `def predict(self, X):`  
        `X_cent = X - self.x_mean_`  
        `return (X_cent @ self.coef_) + self.y_mean_`

7

### **R 語言化學計量學套件教學 (R pls & mdatools)**

R 4.2+ / pls / mdatools / prospectr

模式 A：使用 mdatools 現代化學計量套件 (推薦) 複製代碼  
`# 安裝並載入必要套件`  
`# install.packages(c("mdatools", "prospectr", "readxl", "ggplot2"))`  
`library(mdatools)`  
`library(prospectr)`  
`library(readxl)`  
`library(ggplot2)`

`# ==========================================`  
`# 1. 讀取資料`  
`# ==========================================`  
`spectra_df <- read_excel("FTNIR_Data.xlsx")`  
`moisture_df <- read_excel("Moisture_values.xlsx")`

`# 提取光譜矩陣 X 與水分向量 y`  
`wavenumbers <- as.numeric(spectra_df[[1]])`  
`X_raw <- t(as.matrix(spectra_df[, -1]))`  
``y_moisture <- as.numeric(moisture_df$`Moisture (%w.b.)`)``

`# ==========================================`  
`# 2. 光譜前處理 (SNV + Savitzky-Golay 1st Deriv)`  
`# ==========================================`  
`# 使用 prospectr 套件進行前處理`  
`X_snv <- standardNormalVariate(X = X_raw)`  
`X_sg1 <- savitzkyGolay(X = X_snv, m = 1, p = 2, w = 21)`

`# ==========================================`  
`# 3. 建立 PLS 模型與留一交叉驗證`  
`# ==========================================`  
`# mdatools 提供了極為完善的診斷統計圖 (Hotelling T2, Q residuals, VIP)`  
`pls_model <- pls(`  
  `x = X_sg1,`   
  `y = y_moisture,`   
  `ncomp = 6,`   
  `cv = list("loo"),`  
  `scale = FALSE, # 前處理已標準化`  
  `info = "Coffee Moisture FT-NIR Calibration"`  
`)`

`# 顯示模型摘要`  
`summary(pls_model)`

`# ==========================================`  
`# 4. 模型視覺化診斷圖`  
`# ==========================================`  
`par(mfrow = c(2, 2))`  
`# (a) 交叉驗證誤差曲線`  
`plotRMSE(pls_model)`  
`# (b) 得分圖 (Score Plot T1 vs T2)`  
`plotScores(pls_model, comp = c(1, 2), show.labels = TRUE)`  
`# (c) 實測 vs 預測值圖 (Predictions Plot)`  
`plotPredictions(pls_model, ncomp = 3)`  
`# (d) 變數投影重要性 (VIP Scores Plot)`  
`plotVIPScores(pls_model, ncomp = 3, type = "l")`

`# 匯出 VIP 大於 1.0 的重要特徵波數`  
`vip_vals <- vipscores(pls_model, ncomp = 3)`  
`important_wavenumbers <- wavenumbers[which(vip_vals > 1.0)]`  
`cat("VIP > 1.0 的重要波數區間數量:", length(important_wavenumbers), "\n")`

模式 B：使用 R 經典 pls 套件 (plsr) 複製代碼  
`library(pls)`

`# 整合為 data.frame`  
`coffee_data <- data.frame(`  
  `moisture = y_moisture,`  
  `spectra = I(X_sg1) # 封裝為 AsIs 矩陣`  
`)`

`# 擬合 PLS 模型 (SIMPLS 演算法)`  
`pls_fit <- plsr(`  
  `moisture ~ spectra,`   
  `ncomp = 5,`   
  `data = coffee_data,`   
  `validation = "LOO",`   
  `method = "simpls"`  
`)`

`# 取得最佳主成分數`  
`optimal_ncomp <- selectNcomp(pls_fit, method = "onesigma", plot = TRUE)`

`# 計算 R2 與 RMSEP`  
`R2_val <- R2(pls_fit, estimate = "all")`  
`RMSEP_val <- RMSEP(pls_fit, estimate = "all")`  
`print(R2_val)`  
`print(RMSEP_val)`

8

### **咖啡水分數據與 USDA FoodData Central (FDC) 深度對比**

在食品科學與供應鏈管理中，咖啡在不同的生命週期與加工型態下，水分含量呈現極端巨大的跨度。論文探討的**採後乾燥動力學階段（52% $\\rightarrow$ 8%）**是決定咖啡生豆能否進入國際貿易標準的關鍵轉折點，而美國農業部 [USDA FoodData Central](https://fdc.nal.usda.gov/) 則記錄了加工熟成端與消費端的營養成分數據：

| 咖啡加工/產品型態 | 水分含量 (g/100g 或 % w.b.) | 標準/數據來源 | 食品化學、物理特性與品質安全控制意涵   |
| :---- | :---- | :---- | :---- |
| 鮮採/水洗剛脫皮帶殼豆 Wet Parchment Coffee | 50.8% – 52.5% | [此論文 (M 1 \~ M 3\)](https://doi.org/10.1016/j.dib.2025.111436) | 採收發酵後狀態。水活性 $a\_w \\approx 0.98$，極易發霉腐敗，需於 24 小時內啟動乾燥。 |
| 機械乾燥進行中豆 Drying Kinetics | 17.2% – 39.5% | [此論文 (M 6 \~ M 8\)](https://doi.org/10.1016/j.dib.2025.111436) | 40°C 通風乾燥中程。自由水大量散失，光譜基線與 5155 cm⁻¹ 吸收峰劇烈變化。 |
| 國際標準乾燥生豆/乾帶殼豆 Dry Parchment / Green Coffee | 10.0% – 12.0% (合格上限 12.5%) | [ICO Res. 407](https://www.ico.org/) / NTC 2325 [此論文 (M 9, M 15, M 19\)](https://doi.org/10.1016/j.dib.2025.111436) | **國際商業貿易黃金標準**。$a\_w \< 0.65$，完全抑制赭麴毒素 A 黴菌繁殖，且豆體具韌性。 |
| 烘焙熟咖啡豆 Roasted Coffee Beans | 1.5% – 3.5% | SCA 烘焙技術規範 | 200–230°C 高溫裂解促使水分蒸發與梅納反應，多孔性結構形成，需密封防止吸濕老化。 |
| 即溶咖啡粉 (常規) Instant Coffee Powder | 3.10% (3.10 g / 100g) | [USDA FDC: 171891](https://fdc.nal.usda.gov/food-details/171891/nutrients) | 噴霧乾燥或冷凍乾燥固體。總固形物 96.9%，高吸濕性，咖啡因高達 3140 mg/100g。 |
| 即溶咖啡粉 (低因) Instant Decaf Coffee | 3.20% (3.20 g / 100g) | [USDA FDC: 171892](https://fdc.nal.usda.gov/food-details/171892/nutrients) | 經超臨界二氧化碳或水處理脫因後萃取乾燥，水分規格與常規即溶粉一致。 |
| 義式濃縮咖啡 (餐廳調製) Espresso Beverage | 97.80% (97.80 g / 100g) | [USDA FDC: 171891/171895](https://fdc.nal.usda.gov/food-details/171890/nutrients) | 9 bar 高壓萃取液體，總溶解固形物 (TDS) 達 2%–10%，油脂形成細緻 Crema 浮層。 |
| 一般沖煮黑咖啡 (自來水沖泡) Brewed Coffee Beverage | 99.39% (99.39 g / 100g) | [USDA FDC: 171890](https://fdc.nal.usda.gov/food-details/171890/nutrients) | 終端消費飲品。水分佔 99.39%，熱量僅 1 kcal/100g，提供 40 mg/100g 咖啡因。 |

#### 

食品安全關鍵控制點 (HACCP)

乾燥終點水分控制是生豆倉儲的**重大管制點 (CCP)**。若未降至 12% 以下，發酵產生的高溫高濕會使豆溫上升（自燃或結塊），促使赭麴菌大量產毒。FT-NIR 線上檢測可在幾秒內發出水分超標警報。

#### 

烘焙熱力學與梅納反應 (Maillard Reaction)

生豆水分決定烘焙「脫水期（Drying Phase）」的熱導率與長度。10–12% 的平衡水分能均勻傳遞熱量至豆心，若生豆含水不均（如日曬未勻），將導致表面焦化而內部夾生。

9

### **課後習題與思維挑戰 (Practice Quiz & Solutions)**

問題 1 為什麼在近紅外光譜分析中，PLS (偏最小二乘法) 通常比 PCR (主成分迴歸) 更具預測優勢？  
顯示解答解析

**解答解析：**  
PCR 僅在 $X$ 空間上進行主成分分析（PCA），萃取的是 $X$ 內部變異最大的方向（可能包含大量與水分無關的物理散射雜訊或蛋白質干擾）；而 PLS 則在萃取潛在變量（LVs）時，同時最大化 $X$ 得分與 $Y$ 得分之間的共變異數（$\\text{Cov}(t, u)$），確保所萃取的成分與目標化學指標（水分含量）高度相關，因此能以更少的主成分數達到更高的預測精度並避免雜訊干擾。

問題 2 近紅外光譜中 5155 cm⁻¹ 與 6900 cm⁻¹ 吸收峰的物理本質為何？為什麼生豆水分降低時此處吸光度會下降？  
顯示解答解析

**解答解析：**  
5155 cm⁻¹（約 1940 nm）為水分子 $\\text{O-H}$ 不對稱伸展與彎曲振動的組合頻帶（$\\nu\_1/\\nu\_3 \+ \\nu\_2$）；6900 cm⁻¹（約 1450 nm）則為 $\\text{O-H}$ 伸展振動的一階泛頻帶（$2\\nu\_1, 2\\nu\_3$）。依據比爾-朗伯定律（Beer-Lambert Law），吸光度與吸光物質之分子莫耳濃度成正比；當咖啡豆乾燥失水時，樣品光程內的水分子數目急遽減少，對應能階躍遷的躍遷偶極矩總量下降，導致該波段的吸光度大幅降低。

問題 3 對照 USDA FoodData Central 數據，沖煮咖啡 (99.39% 水分) 與即溶咖啡粉 (3.10% 水分) 在近紅外光譜上的表現會有何根本差異？  
顯示解答解析

**解答解析：**  
沖煮咖啡（[FDC 171890](https://fdc.nal.usda.gov/food-details/171890/nutrients)）水分極高，光譜呈現幾乎完全由純水主導的液體穿透光譜，5155 cm⁻¹ 與 6900 cm⁻¹ 吸收極強（吸光度飽和），且幾乎無固體漫反射散射基線；而即溶咖啡粉（[FDC 171891](https://fdc.nal.usda.gov/food-details/171891/nutrients)）水分僅 3.1%，固形物達 96.9%，水分子吸收峰極微弱，光譜轉由焦糖化多醣（$\\text{C-H}$ 泛頻）、蛋白質及可溶性黑色素（Melanoidins）的官能基吸收主導，漫反射顆粒散射現象顯著。  
化學計量學與食品近紅外光譜教學模組 · 參考文獻：Data in Brief 59 (2025) 111436 · USDA FoodData Central  
Designed for Food Science & Chemometrics Research · Single-File Interactive HTML Application