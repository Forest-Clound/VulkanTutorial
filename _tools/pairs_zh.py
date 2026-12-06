"""临时脚本：看某个英文词在已完成页面里被译成了什么。
python -I -X utf8 _pairs.py <组名,...> <英文正则> <中文定位正则>
只列“译文里找不到中文定位正则”的块（找到的只计数），用来找少数派的写法。"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vt  # noqa: E402

groups = set(sys.argv[1].split(','))
en = re.compile(sys.argv[2], re.I)
zh = re.compile(sys.argv[3])
ok = 0
rows = []
for p in vt.load_pages()['pages']:
    pid = p['id']
    if p['group'] not in groups or vt.state_of(pid) != 'done':
        continue
    src = {bid: txt for bid, typ, txt in vt.read_blocks(pid) if not typ.startswith('code')}
    for bid, t in vt.read_zh(pid).items():
        s = src.get(bid, '')
        m = en.search(s)
        if not m or not t:
            continue
        if zh.search(t):
            ok += 1
        else:
            rows.append((pid.split('/')[-1], bid, s[max(0, m.start() - 50):m.end() + 40].replace('\n', ' '), t[:230].replace('\n', ' ')))
print('matches: %d, other: %d' % (ok, len(rows)))
for pid, bid, s, t in rows[:int(os.environ.get('PAIRS_MAX', '12'))]:
    print('%s %s\n   EN …%s…\n   ZH %s…' % (pid, bid, s, t))
