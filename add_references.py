import io

file_path = r'D:\opencode\coffee_fntir_pls_tutorial\FTNIR_咖啡水分PLS迴歸教學網.html'
with io.open(file_path, 'r', encoding='utf-8') as f:
    text = f.read()

new_section = """
            <!-- Chapter 11: References & Further Reading -->
            <section id="references" class="glass-card rounded-3xl p-6 sm:p-8 space-y-6 mb-8">
                <div class="flex items-center space-x-3">
                    <div class="w-8 h-8 rounded-lg bg-indigo-100 text-indigo-800 dark:bg-indigo-900/60 dark:text-indigo-300 flex items-center justify-center font-bold">11</div>
                    <h3 class="text-xl sm:text-2xl font-bold text-slate-900 dark:text-slate-100">延伸閱讀與參考文獻 (References & Further Reading)</h3>
                </div>
                
                <p class="text-sm text-slate-600 dark:text-slate-300">
                    本課程的數據集與相關背景知識衍生自以下學術文獻。若您希望深入了解不同加工處理法（如水洗、半日曬）對咖啡豆水分吸附等溫線 (Sorption Isotherms) 與中紅外光譜特徵的影響，推薦進一步閱讀原典：
                </p>

                <div class="grid gap-4 sm:grid-cols-1 lg:grid-cols-1">
                    
                    <!-- Paper 1 -->
                    <a href="./references/2010-Moisturesorptionisothermsandisostericheatofsorptionofcoffeeindifferentprocessinglevels.pdf" target="_blank" class="block p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 hover:border-indigo-400 dark:hover:border-indigo-500 hover:shadow-md transition-all group">
                        <div class="flex items-start gap-3">
                            <div class="mt-1 flex-shrink-0 text-indigo-500">
                                <i data-lucide="book-open" class="w-5 h-5"></i>
                            </div>
                            <div class="space-y-1.5">
                                <h4 class="font-bold text-sm text-slate-800 dark:text-slate-200 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">Moisture sorption isotherms and isosteric heat of sorption of coffee in different processing levels</h4>
                                <p class="text-xs text-slate-500 dark:text-slate-400 font-medium">Paulo C. Corrêa, et al. (2010)</p>
                                <p class="text-xs text-slate-600 dark:text-slate-300 line-clamp-2">探討不同加工階段的咖啡豆其解吸等溫線與熱力學特性之變化，為咖啡生豆儲存與乾燥提供基礎理論支持。</p>
                            </div>
                        </div>
                    </a>

                    <!-- Paper 2 -->
                    <a href="./references/s41598-024-83702-y.pdf" target="_blank" class="block p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 hover:border-indigo-400 dark:hover:border-indigo-500 hover:shadow-md transition-all group">
                        <div class="flex items-start gap-3">
                            <div class="mt-1 flex-shrink-0 text-indigo-500">
                                <i data-lucide="file-text" class="w-5 h-5"></i>
                            </div>
                            <div class="space-y-1.5">
                                <h4 class="font-bold text-sm text-slate-800 dark:text-slate-200 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">Mathematical modeling of water sorption isotherms in specialty coffee beans processed by wet and semidry postharvest methods</h4>
                                <p class="text-xs text-slate-500 dark:text-slate-400 font-medium">Gentil A. Collazos-Escobar, et al. (Scientific Reports, 2024)</p>
                                <p class="text-xs text-slate-600 dark:text-slate-300 line-clamp-2">針對水洗與半日曬精品咖啡豆之水分吸附等溫線進行數學建模，並使用多種知名物理模型（如 GAB, Peleg）進行擬合與熱力學預測。</p>
                            </div>
                        </div>
                    </a>

                    <!-- Paper 3 -->
                    <a href="./references/1-s2.0-S235234092400920X-main.pdf" target="_blank" class="block p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 hover:border-indigo-400 dark:hover:border-indigo-500 hover:shadow-md transition-all group">
                        <div class="flex items-start gap-3">
                            <div class="mt-1 flex-shrink-0 text-indigo-500">
                                <i data-lucide="database" class="w-5 h-5"></i>
                            </div>
                            <div class="space-y-1.5">
                                <h4 class="font-bold text-sm text-slate-800 dark:text-slate-200 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors">Data in Brief: Water sorption isotherms and mid-infrared spectra of dried parchment coffee beans</h4>
                                <p class="text-xs text-slate-500 dark:text-slate-400 font-medium">Gentil A. Collazos-Escobar, et al. (Data in Brief, 2024)</p>
                                <p class="text-xs text-slate-600 dark:text-slate-300 line-clamp-2">公開發表的開源數據集，包含不同處理法的咖啡豆中紅外光譜（Mid-infrared Spectra）與水分吸附熱力學數據，是開發機器學習預測模型的重要資料庫。</p>
                            </div>
                        </div>
                    </a>

                </div>
            </section>
"""

footer_idx = text.find('<!-- Footer -->')
if footer_idx != -1:
    new_text = text[:footer_idx] + new_section + text[footer_idx:]
    with io.open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_text)
    print('Successfully inserted references section.')
else:
    print('Error: Footer not found.')
