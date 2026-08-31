import io
import re

file_path = r'D:\opencode\coffee_fntir_pls_tutorial\FTNIR_咖啡水分PLS迴歸教學網.html'
with io.open(file_path, 'r', encoding='utf-8') as f:
    text = f.read()

new_chapter = """
            <!-- Chapter 2: MSI and NIR Application -->
            <section id="msi-nir-application" class="glass-card rounded-3xl p-6 sm:p-8 space-y-6">
                <div class="flex items-center space-x-3">
                    <div class="w-8 h-8 rounded-lg bg-emerald-100 text-emerald-800 dark:bg-emerald-900/60 dark:text-emerald-300 flex items-center justify-center font-bold">2</div>
                    <h3 class="text-xl sm:text-2xl font-bold text-slate-900 dark:text-slate-100">水分吸附等溫線 (MSI) 與 NIR 在乾燥過程的應用</h3>
                </div>

                <div class="rounded-2xl border border-emerald-200/70 dark:border-emerald-900/60 bg-emerald-50/60 dark:bg-emerald-950/25 p-4 sm:p-5">
                    <p class="text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-300 flex items-center gap-1.5 mb-2.5">
                        <i data-lucide="target" class="w-4 h-4"></i>學習目標 · 學完本章你能夠
                    </p>
                    <ul class="space-y-2 text-sm text-slate-600 dark:text-slate-300">
                        <li class="flex items-start gap-2"><i data-lucide="check-circle-2" class="w-4 h-4 mt-0.5 flex-shrink-0 text-emerald-500"></i><span>理解水分吸附等溫線 (Moisture Sorption Isotherms, MSI) 的物理意義與水分活度 (Aw) 的關係</span></li>
                        <li class="flex items-start gap-2"><i data-lucide="check-circle-2" class="w-4 h-4 mt-0.5 flex-shrink-0 text-emerald-500"></i><span>說明如何結合 MSI 模型與近紅外光譜 (NIR) 技術，在乾燥過程中進行即時熱力學監控</span></li>
                    </ul>
                </div>

                <div class="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed space-y-4">
                    <p>
                        在農產品與食品乾燥工程中，<strong>水分吸附等溫線 (Moisture Sorption Isotherms, MSI)</strong> 是描述在特定溫度下，食品內部平衡水分含量（Equilibrium Moisture Content, EMC）與環境相對濕度（或水分活度，Water Activity, $A_w$）之間關係的重要熱力學曲線。
                    </p>
                    <p>
                        對於咖啡豆而言，乾燥與儲存過程受 MSI 的直接影響。MSI 通常呈現 S 型曲線（Type II 等溫線），可以用來預測咖啡豆在特定儲存環境下是否會吸濕發霉或過度脫水。常見的擬合數學模型包括 GAB 模型、Peleg 模型與 Henderson 模型（參考文獻：Collazos-Escobar 等人, 2024）。
                    </p>
                    
                    <div class="bg-indigo-50/70 dark:bg-indigo-950/30 p-5 rounded-2xl border border-indigo-200 dark:border-indigo-800/50 mt-4">
                        <h4 class="font-bold text-indigo-900 dark:text-indigo-200 text-sm flex items-center gap-2 mb-3">
                            <i data-lucide="activity" class="w-4 h-4"></i> MSI 搭配近紅外光譜 (NIR) 的創新應用
                        </h4>
                        <ul class="space-y-3 text-sm text-slate-700 dark:text-slate-300 list-disc list-inside">
                            <li>
                                <strong>捕捉結合水與自由水的變化：</strong> NIR 光譜對 $O-H$ 鍵極度敏感。結合 MSI 分析，NIR 不僅能預測「總水分」，更能從光譜特定波段（如 1932 nm 附近）的峰值位移與強度變化，區分出「強結合水 (Monolayer water)」、「多分子層水」與「自由水 (Free water)」。
                            </li>
                            <li>
                                <strong>等量吸附熱 (Isosteric Heat of Sorption) 的即時估算：</strong> 從 MSI 可推導出蒸發水分所需的最低能量（吸附熱）。透過建立 NIR 與 MSI 參數的 PLS 迴歸模型，可以利用光譜即時預測乾燥槽內咖啡豆的熱力學狀態，優化乾燥機的熱能輸入，節省能源（參考文獻：Corrêa 等人, 2010）。
                            </li>
                            <li>
                                <strong>非破壞性保水性監測：</strong> 不同加工法（如水洗、半日曬）會改變豆體內部的多孔結構，進而改變 MSI。NIR 可透過光譜散射特徵（如吸光度基線偏移），間接反映多孔結構的變化，為不同處理法的咖啡豆提供專屬的精準乾燥控制。
                            </li>
                        </ul>
                    </div>
                </div>
            </section>

"""

# Find where to insert (before Chapter 2)
idx = text.find('<!-- Chapter 2:')

if idx != -1:
    before = text[:idx]
    after = text[idx:]
    
    # We need to increment chapters in `after`
    # Match strings like `Chapter 2:`, `Chapter 3:` etc.
    def repl_comment(m):
        num = int(m.group(1))
        return f"Chapter {num+1}:"
    after = re.sub(r'Chapter (\d+):', repl_comment, after)
    
    # Match strings like `<div class="w-8 h-8 rounded-lg ...">2</div>`
    # We will search for all <div class="w-8 h-8 rounded-lg ...">N</div> and replace N with N+1
    def repl_div(m):
        prefix = m.group(1)
        num = int(m.group(2))
        suffix = m.group(3)
        return f"{prefix}{num+1}{suffix}"
    
    after = re.sub(r'(<div class="w-8 h-8 rounded-lg [^>]*flex items-center justify-center font-bold">)(\d+)(</div>)', repl_div, after)
    
    # Write it back
    new_text = before + new_chapter + after
    with io.open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_text)
    print("Successfully inserted MSI chapter and incremented subsequent chapters.")
else:
    print("Error: Could not find Chapter 2")
