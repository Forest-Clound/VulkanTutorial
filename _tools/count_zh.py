"""临时脚本：数一数某几组不同写法在已完成页面里各用了多少块（统一写法之前先看多数派）。
python -I -X utf8 _count_zh.py <组名,...> <写法1> <写法2> ..."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vt  # noqa: E402

groups = set(sys.argv[1].split(','))
pats = sys.argv[2:]
counts = {p: [0, set()] for p in pats}
for p in vt.load_pages()['pages']:
    pid = p['id']
    if p['group'] not in groups or vt.state_of(pid) != 'done':
        continue
    for bid, t in vt.read_zh(pid).items():
        for p in pats:
            if re.search(p, t):
                counts[p][0] += 1
                counts[p][1].add(pid.split('/')[-1] if len(counts[p][1]) < 99 else pid)
for p in pats:
    pages = sorted(counts[p][1])
    print('%-22s %4d 块 / %2d 页   %s' % (p, counts[p][0], len(pages), ' '.join(pages[:14]) + (' …' if len(pages) > 14 else '')))
