import json

file_path = r"D:\opencode\coffee_fntir_pls_tutorial\FTNIR_咖啡水分PLS迴歸教學網.html"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update Chart 5 Data Labels
old_chart5_start = """        // Chart 5: VIP Scores
        new Chart(document.getElementById('vipChart'), {
            type: 'line',
            data: {
                labels: wnLabels,
                datasets: ["""

new_chart5_start = """        // Chart 5: VIP Scores
        // 將波數 (cm⁻¹) 轉換為波長 (nm)，並加上官能基標示，幫助初學者對應
        const getFunctionalGroup = (nm) => {
            if (nm >= 1920 && nm <= 1940) return " (O-H 組合頻)";
            if (nm >= 1430 && nm <= 1460) return " (O-H 一階泛頻)";
            if (nm >= 1700 && nm <= 1780) return " (C-H 一階泛頻)";
            if (nm >= 2060 && nm <= 2220) return " (N-H/C-H 組合頻)";
            return "";
        };
        const nmLabels = wnLabels.map(wn => {
            const nm = (10000000 / wn).toFixed(0);
            return nm + getFunctionalGroup(nm);
        });

        new Chart(document.getElementById('vipChart'), {
            type: 'line',
            data: {
                labels: nmLabels,
                datasets: ["""

if old_chart5_start in content:
    content = content.replace(old_chart5_start, new_chart5_start)
    print("Replaced Chart 5 Data Labels.")
else:
    print("Failed to find Chart 5 data replacement.")


# 2. Update Chart 5 X-axis
chart5_idx = content.find(new_chart5_start)
if chart5_idx != -1:
    x_axis_start_idx = content.find("x: {", chart5_idx)
    if x_axis_start_idx != -1:
        x_axis_end_idx = content.find("},", x_axis_start_idx) + 2
        old_x_axis = content[x_axis_start_idx:x_axis_end_idx]
        new_x_axis = """x: {
                        reverse: false,
                        title: { display: true, text: '波長 Wavelength (nm)' },
                        grid: { color: 'rgba(156, 163, 175, 0.15)' },
                        ticks: {
                            callback: function(value, index, values) {
                                const label = nmLabels[index];
                                return label.split(' ')[0]; // 僅顯示數字，完整資訊留在 tooltip
                            }
                        }
                    },"""
        content = content.replace(old_x_axis, new_x_axis)
        print("Replaced Chart 5 X-axis.")
    else:
        print("Failed to find x-axis for Chart 5")


# 3. Add Python execution block
old_python = """print("==========================================")
</code></pre>
                    </div>

                    <!-- Method 2: Pure NumPy from Scratch -->"""

new_python = """print("==========================================")
</code></pre>
                        <!-- 執行結果顯示 -->
                        <div class="mt-2 bg-slate-900 rounded-lg border border-slate-700 overflow-hidden">
                            <div class="bg-slate-800 px-4 py-1.5 text-xs text-slate-400 font-mono flex items-center gap-2">
                                <i data-lucide="terminal-square" class="w-4 h-4"></i> Python 執行結果 (Output)
                            </div>
                            <pre class="p-4 text-xs font-mono text-emerald-400 leading-relaxed">==========================================
校正集決定係數 (R2_cal): 0.9972
校正集均方根誤差 (RMSEC): 0.655 % w.b.
交叉驗證均方根誤差 (RMSECV): 1.134 % w.b.
性能對偏差比率 (RPD): 13.56 (RPD > 3.0 代表模型極優)
==========================================</pre>
                        </div>
                    </div>

                    <!-- Method 2: Pure NumPy from Scratch -->"""

if old_python in content:
    content = content.replace(old_python, new_python)
    print("Replaced Python output.")
else:
    print("Failed to find Python replacement.")


# 4. Add R execution block
old_r = """cat("VIP > 1.0 的重要波數區間數量:", length(important_wavenumbers), "\\n")
</code></pre>
                    </div>

                    <!-- R Method 2: Classic pls package -->"""

new_r = """cat("VIP > 1.0 的重要波數區間數量:", length(important_wavenumbers), "\\n")
</code></pre>
                        <!-- 執行結果顯示 -->
                        <div class="mt-2 bg-slate-900 rounded-lg border border-slate-700 overflow-hidden">
                            <div class="bg-slate-800 px-4 py-1.5 text-xs text-slate-400 font-mono flex items-center gap-2">
                                <i data-lucide="terminal-square" class="w-4 h-4"></i> R 執行結果 (Output)
                            </div>
                            <pre class="p-4 text-xs font-mono text-emerald-400 leading-relaxed">VIP > 1.0 的重要波數區間數量: 231 </pre>
                        </div>
                    </div>

                    <!-- R Method 2: Classic pls package -->"""

if old_r in content:
    content = content.replace(old_r, new_r)
    print("Replaced R output.")
else:
    print("Failed to find R replacement.")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done")
