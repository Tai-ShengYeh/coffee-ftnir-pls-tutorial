# -*- coding: utf-8 -*-
"""語法檢查 + 文字量統計（分「預設可見」與「含收合」兩種）。"""
import re

p = 'index.html'
s = open(p, encoding='utf-8').read()
scripts = re.findall(r'<script>(.*?)</script>', s, re.S)
open('qa_extracted.js', 'w', encoding='utf-8').write(scripts[-1])


def strip_text(b, drop_details):
    t = re.sub(r'<script.*?</script>', '', b, flags=re.S)
    t = re.sub(r'<pre.*?</pre>', '', t, flags=re.S)
    if drop_details:
        # 收合區只算 <summary> 那一行，內文預設看不到
        t = re.sub(r'<details.*?</details>', lambda m: ' '.join(
            re.findall(r'<summary[^>]*>(.*?)</summary>', m.group(0), re.S)), t, flags=re.S)
        # 預設 hidden 的區塊（習題解答、測驗面板）使用者一開始也看不到
        t = re.sub(r'<div[^>]*class="[^"]*hidden[^"]*"[^>]*>.*?</div>', ' ', t, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


body = s.split('<main', 1)[1].split('</main>', 1)[0]
parts = re.split(r'<section id="([a-z0-9\-]+)"', body)
tv = ta = 0
print(f"{'section':<24}{'可見':>8}{'含收合':>9}")
for i in range(1, len(parts), 2):
    sid = parts[i]
    b = parts[i + 1].split('<section id=')[0]
    v, a = len(strip_text(b, True)), len(strip_text(b, False))
    tv += v
    ta += a
    print(f"{sid:<24}{v:>8}{a:>9}")
print(f"{'TOTAL':<24}{tv:>8}{ta:>9}")
