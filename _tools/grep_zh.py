"""在已完成页面的译文里查找：python -I -X utf8 grep_zh.py <正则> [组名 ...]
列出命中的页面、块号、译文片段（前后各 30 个字）和该块原文里的对应位置提示。只读。
组名省略时查全部课程。正则写在双引号里；控制台里反斜杠容易出错，能用字符类就别用反斜杠。"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vt  # noqa: E402

pat = re.compile(sys.argv[1])
want = set(sys.argv[2:])
n = 0
pages = 0
for p in vt.load_pages()['pages']:
    pid = p['id']
    if (want and p['group'] not in want) or vt.state_of(pid) != 'done':
        continue
    src = {bid: txt for bid, _, txt in vt.read_blocks(pid)}
    hits = []
    for bid, t in vt.read_zh(pid).items():
        for m in pat.finditer(t):
            hits.append('  %s …%s…' % (bid, t[max(0, m.start() - 30):m.end() + 30].replace('\n', ' ')))
    if hits:
        pages += 1
        n += len(hits)
        print(pid)
        for h in hits[:8]:
            print(h)
        if len(hits) > 8:
            print('  …另有 %d 处' % (len(hits) - 8))
print('zh hits: %d on %d pages' % (n, pages))
