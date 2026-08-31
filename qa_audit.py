# -*- coding: utf-8 -*-
"""最終稽核：確認全站沒有與 coffee_data.json 衝突的殘留數字。"""
import json, re

s = open('index.html', encoding='utf-8').read()
d = json.load(open('coffee_data.json', encoding='utf-8'))
M = d['metrics']

# 只看「人看得到的內容」：去掉 JSON 資料塊與 script
vis = re.sub(r'<script id="coffee-data".*?</script>', '', s, flags=re.S)
# 保留 embedded-ipynb / embedded-rmd：學生下載的檔案也必須數字一致
keep = dict(re.findall(r'<script type="text/plain" id="(embedded-[a-z]+)">(.*?)</script>', vis, re.S))
vis = re.sub(r'<script(?! type="text/plain").*?</script>', '', vis, flags=re.S)
vis += '\n'.join(keep.values())
print('（稽核範圍含下載用檔案：%s）' % (', '.join(keep) if keep else '未找到'))

print('== 1. 舊的、已被取代的數值是否還殘留 ==')
stale = {
    '0.502': '模擬時期 RMSEC', '1.684': '模擬時期 RMSECV', '8.92': '模擬時期 RPD',
    '0.9989': '模擬時期 R2cal', '20250831': '模擬 seed',
    'generate_demo_data': '舊腳本名', 'demo_data.json': '舊資料檔',
    'window_length=7,': '舊 SG 窗寬', '示範資料': '示範資料宣稱', '依論文報告': '重建宣稱',
}
bad = 0
for k, why in stale.items():
    n = vis.count(k)
    if n:
        bad += n
        print(f'  [殘留] {k!r} ({why}) 出現 {n} 次')
        for m in list(re.finditer(re.escape(k), vis))[:2]:
            print('      …' + re.sub(r'\s+', ' ', vis[max(0, m.start()-70):m.end()+50]))
print('  無殘留' if not bad else f'  共 {bad} 處需處理')

print('\n== 2. data-metric 標記涵蓋率 ==')
tags = re.findall(r'data-metric="([a-z_0-9]+)"', vis)
src = dict(d['meta']); src.update(M)
src.update({'unknown_pred': d['unknown']['pred'], 'unknown_rep': d['unknown']['n_rep'],
            'sg_cm': d['meta']['sg_window'] * d['meta']['step'],
            'samp_per_lv': d['meta']['n_samples'] / d['metrics']['n_opt']})
unknown = sorted(set(tags) - set(src))
print(f'  頁面共 {len(tags)} 個 data-metric 標記，鍵別 {len(set(tags))} 種')
print('  未知鍵：' + (', '.join(unknown) if unknown else '無'))

print('\n== 3. 圖表 canvas 與程式碼分頁配對 ==')
cards = re.findall(r'<div class="chart-card" id="(fig-\d)">(.*?)(?=<div class="chart-card"|<div data-checkpoint)', vis, re.S)
for cid, body in cards:
    has_canvas = bool(re.search(r'<canvas id="(\w+)"', body))
    has_code = 'pane-code' in body
    has_guide = 'read-guide' in body
    canvas = re.search(r'<canvas id="(\w+)"', body)
    print(f'  {cid}: canvas={canvas.group(1) if canvas else "無":22s} 程式碼分頁={"有" if has_code else "無"}  讀圖指引={"有" if has_guide else "無"}')

print('\n== 4. 目前公布的核心指標 ==')
for k in ('n_opt', 'rmsec', 'r2cal', 'rmsecv', 'r2cv', 'rpd', 'rer'):
    print(f'  {k:8s} = {M[k]}')

print('\n== 5. 錨點連結是否都存在 ==')
ids = set(re.findall(r'id="([\w\-]+)"', s))
links = set(re.findall(r'href="#([\w\-]+)"', vis))
missing = sorted(links - ids)
print('  失效錨點：' + (', '.join(missing) if missing else '無'))
